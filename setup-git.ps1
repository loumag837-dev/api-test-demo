# 一键推送本项目到 GitHub
#
# 用法（在 api-test-demo 目录下）：
#   powershell -ExecutionPolicy Bypass -File .\setup-git.ps1
#
# 脚本会依次询问：你的名字、邮箱、GitHub 用户名、仓库名。
# 推送时会弹出浏览器让你登录 GitHub，登录并授权即可。

$ErrorActionPreference = "Stop"

# 安装后当前窗口的 PATH 可能没刷新，手动补一下
if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    $gitDir = "C:\Program Files\Git\cmd"
    if (Test-Path "$gitDir\git.exe") {
        $env:Path = "$gitDir;" + $env:Path
    } else {
        Write-Host "未找到 git，请先执行：winget install Git.Git" -ForegroundColor Red
        exit 1
    }
}

Write-Host ""
Write-Host "=== 步骤 1/3：填写 GitHub 信息 ===" -ForegroundColor Cyan
$name  = Read-Host "你的名字（commit 署名，可用拼音）"
$email = Read-Host "你的邮箱（建议用 GitHub 注册邮箱）"
$user  = Read-Host "你的 GitHub 用户名"
$repo  = Read-Host "仓库名（直接回车 = api-test-demo）"
if ([string]::IsNullOrWhiteSpace($repo)) { $repo = "api-test-demo" }

git config user.name  $name
git config user.email $email

Write-Host ""
Write-Host "=== 步骤 2/3：创建空仓库 ===" -ForegroundColor Cyan
Write-Host "即将打开 GitHub 新建仓库页面，请："
Write-Host "  · Repository name 填：$repo"
Write-Host "  · 选择 Public"
Write-Host "  · 不要勾选 README / .gitignore / license"
Start-Process "https://github.com/new?name=$repo&visibility=public"
Read-Host "建好之后回到这里，按回车继续"

if (-not (Test-Path ".git")) {
    git init -b main
}

git add .
git commit -m "feat: requests + pytest 接口自动化测试框架（含本地 Mock 服务与 HTML 报告）"

$remote = "https://github.com/$user/$repo.git"
git remote remove origin 2>$null
git remote add origin $remote

Write-Host ""
Write-Host "=== 步骤 3/3：推送 ===" -ForegroundColor Cyan
Write-Host "如果弹出浏览器要求登录 GitHub，登录并授权即可。" -ForegroundColor Yellow
git push -u origin main
if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "推送失败。常见原因：建仓库时勾选了 README / .gitignore。" -ForegroundColor Yellow
    Write-Host "在项目目录依次执行下面两条即可解决：" -ForegroundColor Yellow
    Write-Host "  git pull --rebase origin main" -ForegroundColor Yellow
    Write-Host "  git push -u origin main" -ForegroundColor Yellow
    exit 1
}

Write-Host ""
Write-Host "完成！仓库地址：$remote" -ForegroundColor Green
Write-Host "打开确认一下代码和 report.html 都在。" -ForegroundColor Green
