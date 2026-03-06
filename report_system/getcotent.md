powershell -Command "Get-Content d:renaflows_v3_city\text.txt -Encoding Unicode | Out-File -FilePath d:renaflows_v3_city\text_utf8.txt -Encoding utf8"



Get-ChildItem -Recurse -File -Exclude ".git","venv","__pycache__","data","logs" | Select-String -Pattern "outputs" >> text_clean.txt


git log -n 3 --stat --oneline
