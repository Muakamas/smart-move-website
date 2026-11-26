# Démarre le site SMART MOVE en local (Windows PowerShell).
#   .\scripts\demarrer.ps1          installe si besoin, puis lance le site
#   .\scripts\demarrer.ps1 -Demo    ajoute des données de démonstration
# Si Windows refuse d'exécuter le script, lancer une fois :
#   Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
param([switch]$Demo)
$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")

function Fail($msg) { Write-Host $msg -ForegroundColor Red; exit 1 }
function Run($exe, [string[]]$arguments) {
    & $exe @arguments
    if ($LASTEXITCODE -ne 0) { Fail "Échec de : $exe $($arguments -join ' ')" }
}

# Python : lanceur « py » de préférence, sinon « python ».
$py = $null
if (Get-Command py -ErrorAction SilentlyContinue) { $py = "py" }
elseif (Get-Command python -ErrorAction SilentlyContinue) { $py = "python" }
if (-not $py) { Fail "Python 3.10 ou plus récent est requis : https://www.python.org/downloads/ (cocher « Add python.exe to PATH »)." }
& $py -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)"
if ($LASTEXITCODE -ne 0) { Fail "Python 3.10 ou plus récent est requis." }

if (-not (Test-Path ".venv")) {
    Write-Host "-> Création de l'environnement Python (.venv)..."
    Run $py @("-m", "venv", ".venv")
}
$vpy = ".\.venv\Scripts\python.exe"
Write-Host "-> Installation des dépendances..."
Run $vpy @("-m", "pip", "install", "--quiet", "--upgrade", "pip")
Run $vpy @("-m", "pip", "install", "--quiet", "-r", "requirements.txt")

if (-not (Test-Path ".env")) {
    [System.IO.File]::WriteAllText((Join-Path (Get-Location) ".env"), "SM_DEBUG=1`n")
    Write-Host "-> Fichier .env créé (mode développement)."
}

Write-Host "-> Préparation de la base et du contenu..."
Run $vpy @("manage.py", "migrate", "--verbosity", "0")
Run $vpy @("manage.py", "load_site_content")
Run $vpy @("manage.py", "setup_roles")

# Sous Windows PowerShell 5.1, rediriger la sortie d'erreur d'un programme avec « Stop » lève une exception.
$ErrorActionPreference = "Continue"
& $vpy manage.py shell -c "from django.contrib.auth.models import User; import sys; sys.exit(0 if User.objects.filter(is_superuser=True).exists() else 1)" *> $null
$hasAdmin = ($LASTEXITCODE -eq 0)
$ErrorActionPreference = "Stop"
if (-not $hasAdmin) {
    Write-Host "-> Création de votre compte administrateur (mot de passe de 12 caractères minimum) :"
    Run $vpy @("manage.py", "createsuperuser")
}

if ($Demo) { Run $vpy @("manage.py", "load_demo_data") }

$admin = "gestion/"
$line = Get-Content .env | Where-Object { $_ -match "^SM_ADMIN_PATH=" } | Select-Object -First 1
if ($line) { $admin = $line.Split("=", 2)[1] }
Write-Host ""
Write-Host "  Site            : http://127.0.0.1:8000/"
Write-Host "  Administration  : http://127.0.0.1:8000/$admin"
Write-Host "  Arrêter         : Ctrl+C"
Write-Host ""
& $vpy manage.py runserver 127.0.0.1:8000
