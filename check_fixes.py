import json
with open('frontend/public/questions.json', encoding='utf-8') as f:
    d = json.load(f)['questions']
    for idx in [107, 131, 147, 111]:
        q = next((x for x in d if x['id'] == idx), None)
        print(f"Q{idx}: img={q.get('imagen_path')} alt_c={q.get('alt_c')} alt_d={q.get('alt_d')}")
