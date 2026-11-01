import json, pathlib, sys
root=pathlib.Path(__file__).resolve().parents[1]
qa=json.load(open(root/'QA/MINE_ENTRANCE_INTERIOR_QA_V211_8.json',encoding='utf-8'))
print('V211.8 QA:',qa['status'])
print(json.dumps(qa,ensure_ascii=False,indent=2))
sys.exit(0 if qa['status']=='PASS' else 1)
