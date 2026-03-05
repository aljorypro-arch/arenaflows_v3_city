powershell -Command "Get-Content D:\SovereignCanvas\arenaflows_v2_city\text.txt -Encoding Unicode | Out-File -FilePath D:\SovereignCanvas\arenaflows_v2_city\text_utf8.txt -Encoding utf8"



Get-ChildItem -Recurse -File -Exclude ".git","venv","__pycache__","data","logs" | Select-String -Pattern "outputs" >> text_clean.txt


git log -n 3 --stat --oneline
