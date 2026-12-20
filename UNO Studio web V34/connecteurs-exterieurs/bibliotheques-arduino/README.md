# Connecteur `libraries` + catalogue JSON
Catalogue attendu (exemple : `catalogue.example.json`) :
```json
{ "libraries": [ { "name": "Servo", "version": "1.2.1", "author": "Arduino", "sentence": "…", "url": "https://…", "headers": ["Servo.h"] } ] }
```
API : `catalog()`, `installed()`, `install(name)`, `remove(name)`. Correspond à `V22LibraryManagerDialog`, `_v24_scan_libraries`, `_v24_default_library_paths`.
