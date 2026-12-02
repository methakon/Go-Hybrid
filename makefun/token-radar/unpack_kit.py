import json
import os
import base64

with open('spreadsheet_kit.zip', 'r') as f:
    kit = json.load(f)

for file in kit['files']:
    path = file['path']
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if 'content' in file:
        with open(path, 'w') as out:
            out.write(file['content'])
    elif 'data' in file:
        with open(path, 'wb') as out:
            out.write(base64.b64decode(file['data']))
    else:
        print(f"Skipping {path}: no content or data")
