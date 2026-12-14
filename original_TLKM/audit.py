import pandas as pd
from sklearn.metrics import classification_report, confusion_matrix
from pathlib import Path

root = Path(__file__).resolve().parent
ref = pd.read_csv(root/'reference.csv')
sweep = pd.read_csv(root/'TLKM_CALIMERA_alpha_sweep (5).csv')
top = sweep.sort_values("cost").head(10)
assert (top[['alpha','accuracy','earliness','cost']].values == ref.iloc[:10,:][['alpha','accuracy','uf','cost']].values).all()
test = pd.read_csv(root/'targets.csv')
rows = []
for n in [7,6]:
    pred = pd.read_csv(root/f'TLKM_CALIMERA_preds ({n}).csv')
    assert pred.Datetime.equals(test.Datetime) and pred.y_true.equals(test.Label)
    cm = confusion_matrix(pred.y_true,pred.y_pred).ravel()
    matches = ref.loc[(ref[['tn','fp','fn','tp']].values == cm).all(axis=1)]
    assert len(matches)==1
    r = matches.iloc[0]
    report = classification_report(pred.y_true,pred.y_pred,output_dict=True)
    assert round(report['accuracy'],4)==r.accuracy
    pd.DataFrame(report).T.to_csv(root/'arsip'/f'report_{r.alpha:.4f}.csv')
    rows.append([n,r.alpha,report['accuracy'],*cm,report['macro avg']['f1-score']])
summary = pd.DataFrame(rows,columns=['file','alpha_by_matrix','accuracy','tn','fp','fn','tp','macro_f1'])
summary.to_csv(root/'arsip'/'audit.csv',index=False)
print(summary)
