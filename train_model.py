import json, sys
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
from sklearn.metrics import classification_report, confusion_matrix

def main(path):
    df=pd.read_csv(path)
    df['text']=(df.subject.fillna('')+' '+df.body.fillna('')).str.strip()
    df['key']=df.text.str.lower().str.replace(r'\s+',' ',regex=True)
    df=df[df.key.ne('')].drop_duplicates('key',keep=False)
    x,t,y,z=train_test_split(df.text,df.Label,test_size=.2,random_state=42,stratify=df.Label)
    models={'logistic':LogisticRegression(max_iter=1000,random_state=42),'naive_bayes':MultinomialNB()}
    scores={}
    for name,m in models.items():
        pipe=make_pipeline(TfidfVectorizer(max_features=6000,ngram_range=(1,2),min_df=2),m)
        scores[name]=float(cross_val_score(pipe,x,y,cv=StratifiedKFold(5,shuffle=True,random_state=42),scoring='f1').mean())
    name=max(scores,key=scores.get)
    pipe=make_pipeline(TfidfVectorizer(max_features=6000,ngram_range=(1,2),min_df=2),models[name]).fit(x,y)
    v,m=pipe.steps[0][1],pipe.steps[1][1]
    pred=pipe.predict(t)
    out={'vocabulary':v.vocabulary_,'idf':v.idf_.tolist(),'kind':name,'weights':(m.coef_[0] if name=='logistic' else m.feature_log_prob_[1]-m.feature_log_prob_[0]).tolist(),'bias':float(m.intercept_[0] if name=='logistic' else m.class_log_prior_[1]-m.class_log_prior_[0]),'metrics':{'train':len(x),'test':len(t),'cv':scores,'report':classification_report(z,pred,output_dict=True),'matrix':confusion_matrix(z,pred).tolist()}}
    out['vocabulary']={k:int(i) for k,i in out['vocabulary'].items()}
    with open('model.json','w',encoding='utf8') as f: json.dump(out,f,ensure_ascii=False,separators=(',',':'))
    print(out['metrics'])
if __name__=='__main__': main(sys.argv[1])
