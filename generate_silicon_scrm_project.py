import os, zipfile, pandas as pd, numpy as np
from textwrap import dedent

ROOT = "silicon-supply-chain-risk-dashboard"
os.makedirs(ROOT, exist_ok=True)

folders = [
    "data","models","dashboard","risk_engine",
    "policy_engine","data_loader","notebooks"
]
for f in folders:
    os.makedirs(f"{ROOT}/{f}", exist_ok=True)

# ---------------- DATA ----------------
df = pd.DataFrame({
    "date": pd.date_range("2023-01-01","2024-12-31",freq="M"),
    "price": np.random.uniform(2.2,3.0,24),
    "geo_risk": np.random.uniform(0.3,0.8,24),
    "china_dep": np.random.uniform(0.7,0.9,24),
    "energy_index": np.random.uniform(90,120,24),
    "sic_price": np.random.uniform(24,28,24),
    "gan_price": np.random.uniform(38,45,24),
    "country": ["China","USA","Taiwan","Japan"]*6,
    "company": ["SMIC","Intel","TSMC","Toshiba"]*6
})
df.to_csv(f"{ROOT}/data/silicon_data.csv", index=False)

# ---------------- APP ----------------
with open(f"{ROOT}/app.py","w") as f:
    f.write(dedent("""
    import streamlit as st, pandas as pd, plotly.express as px
    st.set_page_config(layout="wide")
    df=pd.read_csv("data/silicon_data.csv",parse_dates=["date"])

    st.title("Silicon Supply Chain Risk Management Dashboard")

    st.metric("Latest Price ($/kg)",round(df.price.iloc[-1],2))

    st.plotly_chart(px.line(df,x="date",y="price"),use_container_width=True)

    heat = df.pivot_table(index="company",columns="country",values="geo_risk")
    st.plotly_chart(px.imshow(heat,color_continuous_scale="Reds",
                              title="Company vs Country Risk Heatmap"),
                    use_container_width=True)

    risk = df.geo_risk.iloc[-1]*0.4+(1-df.china_dep.iloc[-1])*0.3+(df.energy_index.iloc[-1]/200)*0.3
    st.subheader("Risk Level")
    st.success("LOW" if risk<0.3 else "MEDIUM" if risk<0.6 else "HIGH")
    """))

# ---------------- RISK ENGINE ----------------
with open(f"{ROOT}/risk_engine/risk.py","w") as f:
    f.write("def risk(r): return r['geo_risk']*0.4+(1-r['china_dep'])*0.3+(r['energy_index']/200)*0.3")

# ---------------- POLICY ----------------
with open(f"{ROOT}/policy_engine/policy.py","w") as f:
    f.write("""
def recommend(risk):
    if risk<0.3: return "Normal sourcing"
    if risk<0.6: return "Diversify suppliers"
    return "Emergency sourcing + stockpile"
""")

# ---------------- REQUIREMENTS ----------------
with open(f"{ROOT}/requirements.txt","w") as f:
    f.write("""streamlit
pandas
numpy
plotly
scikit-learn
xgboost
tensorflow
shap
""")

# ---------------- README ----------------
with open(f"{ROOT}/README.md","w") as f:
    f.write("# Silicon Supply Chain Risk Management – MEGA PROJECT")

# ---------------- ZIP ----------------
zip_name = "silicon_scrm_mega_github.zip"
with zipfile.ZipFile(zip_name,"w",zipfile.ZIP_DEFLATED) as z:
    for root,_,files in os.walk(ROOT):
        for file in files:
            z.write(os.path.join(root,file))

print("ZIP CREATED:", zip_name)
