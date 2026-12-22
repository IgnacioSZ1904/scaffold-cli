# Guion de la demo del README. Se genera con VHS (https://github.com/charmbracelet/vhs):
#   vhs docs/demo.tape
# Requisitos: vhs (y ttyd + ffmpeg) y `scaffold` en el PATH (pip install scaffold-forge).

Output docs/demo.gif

Set Shell "bash"
Set FontFamily "JetBrains Mono"
Set FontSize 16
Set Width 1100
Set Height 460
Set Padding 20
Set Theme "Catppuccin Mocha"
Set TypingSpeed 45ms

# Preparación oculta: carpeta temporal vacía, prompt corto e identidad de git.
Hide
Type "rm -rf /tmp/demo && mkdir /tmp/demo && cd /tmp/demo && export PS1='$ ' GIT_AUTHOR_NAME=demo GIT_AUTHOR_EMAIL=demo@example.com GIT_COMMITTER_NAME=demo GIT_COMMITTER_EMAIL=demo@example.com && clear"
Enter
Show

# 1. Plantillas disponibles
Type "scaffold list"
Sleep 300ms
Enter
Sleep 3s
Hide
Type "clear"
Enter
Show

# 2. Vista previa sin tocar el disco
Type "scaffold new mi-api -t python-fastapi --dry-run"
Sleep 300ms
Enter
Sleep 3s
Hide
Type "clear"
Enter
Show

# 3. Generarlo de verdad, con repositorio git
Type "scaffold new mi-api -t python-fastapi --git"
Sleep 300ms
Enter
Sleep 3s
Hide
Type "clear"
Enter
Show

# 4. Modo interactivo
Type "scaffold new"
Sleep 300ms
Enter
Sleep 1s
Type "mi-web"
Sleep 400ms
Enter
Sleep 800ms
Down@400ms 3
Sleep 600ms
Enter
Sleep 800ms
Enter
Sleep 800ms
Enter
Sleep 4s
