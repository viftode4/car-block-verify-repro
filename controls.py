"""Public billing events only. No link to the artificial transfer is assumed."""
import json
from pathlib import Path
targets = {3546: ('RailOneTimePaymentProcessed',13,'railId netPayeeAmount operatorCommission networkFee'),
           2570: ('RailSettled',7,'railId totalSettledAmount totalNetPayeeAmount operatorCommission networkFee settledUpTo')}
found=[]
for file in sorted(Path('controls').glob('*.json')):
    for row in json.loads(file.read_text())['items']:
        d=row.get('decoded') or {}
        if row['address']['hash'].lower()!='0x23b1e018f08bb982348b15a86ee926eebf7f4daa':
            continue
        if d.get('abi',{}).get('name') not in ('RailOneTimePaymentProcessed','RailSettled'):
            continue
        params=d['parameters']
        rail=int(row['topics'][1],16)
        kind,index,fields=targets[rail]
        assert row['transaction_hash']==file.stem and row['index']==index
        assert d['abi']['name']==kind and [p['name'] for p in params]==fields.split()
        raw=row['data'][2:]
        assert [int(p['value']) for p in params]==[rail]+[int(raw[i:i+64],16) for i in range(0,len(raw),64)]
        print(kind,rail,'log',index,'fields',fields,'delivery unknown')
        found.append(rail)
assert sorted(found)==sorted(targets)
