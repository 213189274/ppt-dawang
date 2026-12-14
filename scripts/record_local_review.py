"""Write actual visual/text learning for a single archived material."""
import json
import sys
from pathlib import Path
from import_local_materials import DEFAULT_LIBRARY, save_json

sys.stdin.reconfigure(encoding='utf-8')
import re
if not re.fullmatch(r'local-[a-f0-9]{16}',sys.argv[1]):raise ValueError('Invalid case ID')
folder = DEFAULT_LIBRARY/'条目'/sys.argv[1]
manifest = json.loads((folder/'manifest.json').read_text('utf-8'))
review = json.loads(sys.stdin.read().lstrip('\ufeff'))
assert len(review['rows']) == len(manifest['images'])
if (folder/'review.json').exists():
    old=json.loads((folder/'review.json').read_text('utf8'))
    if old.get('image_hashes')==[x['sha256'] for x in manifest['images']]:raise FileExistsError('Preserve existing review')
    import hashlib
    save_json(folder/('review-'+hashlib.sha256((folder/'review.json').read_bytes()).hexdigest()[:16]+'.json'),old)
review['image_hashes'] = [item['sha256'] for item in manifest['images']]
review['source_url'] = manifest['source_url']
from datetime import date
review['date'] = date.today().isoformat()
save_json(folder/'review.json',review)
print(json.dumps({'id':manifest['id'],'reviewed_images':len(review['rows'])}))
