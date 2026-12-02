import json
import os
import base64

with open('spreadsheet_kit.zip', 'r') as f:
    kit = json.load(f)

for file in kit['files']:
    path = file['path']
    dirname = os.path.dirname(path)
    if dirname:
        os.makedirs(dirname, exist_ok=True)
    if 'content' in file:
        with open(path, 'w') as out:
            out.write(file['content'])
    elif 'data' in file:
        with open(path, 'wb') as out:
            out.write(base64.b64decode(file['data']))
    else:
        # Check if there is an alternative way to get content, maybe it's listed in another field
        pass
