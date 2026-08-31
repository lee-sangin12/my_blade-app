import streamlit as st
import datetime
import pandas as pd
import os

# 데이터 충돌 방지를 위해 새로운 장부 이름을 사용합니다.
DATA_FILE = "final_diabetes_data.csv"
SETTING_FILE = "final_prescription.csv"

# ---- 1. 나의 처방 설정 불러오기 ----
if os.path.exists(SETTING_FILE):
    pref_df = pd.read_csv(SETTING_FILE)
    m_pill = pref_df['아침_먹는약'][0] if not pd.isna(pref_df['아침_먹는약'][0]) else ""
    m_ins = pref_df['아침_인슐린'][0] if not pd.isna(pref_df['아침_인슐린'][0]) else ""
    e_pill = pref_df['저녁_먹는약'][0] if not pd.isna(pref_df['저녁_먹는약'][0]) else ""
    e_ins = pref_df['저녁_인슐린'][0] if not pd.isna(pref_df['저녁_인슐린'][0]) else ""
else:
    m_pill, m_ins, e_pill, e_ins = "", "", "", ""

# ---- 2. 사이드바 (디테일한 처방 설정) ----
with st.sidebar:
    st.header("⚙️ 정밀 처방 설정")
    st.write("빈칸으로 두면 해당 시간대에는 묻지 않습니다.")
    
    st.subheader("💊 먹는 약 (경구약)")
    new_m_pill = st.text_input("아침 먹는 약", m_pill, placeholder="예: 메트포르민 500mg")
    new_e_pill = st.text_input("저녁 먹는 약", e_pill, placeholder="예: 아마릴 2mg")
    
    st.subheader("💉 인슐린 주사")
    new_m_ins = st.text_input("아침 인슐린", m_ins, placeholder="예: 초속효성 4단위")
    new_e_ins = st.text_input("저녁/취침 인슐린", e_ins, placeholder="예: 란투스 10단위")
    
    if st.button("처방 설정 저장하기", use_container_width=True):
        pd.DataFrame({
            "아침_먹는약": [new_m_pill], "아침_인슐린": [new_m_ins],
            "저녁_먹는약": [new_e_pill], "저녁_인슐린": [new_e_ins]
        }).to_csv(SETTING_FILE, index=False, encoding='utf-8-sig')
        st.success("처방이 세분화되어 저장되었습니다!")
        st.rerun()

# ---- 3. 메인 화면 (초간편 분리 기록) ----
st.title('당뇨 정밀 분석 프로 🩺')
st.write('먹는 약과 인슐린을 분리하여 정확한 원인을 분석합니다.')
st.divider()

st.subheader("🩸 오늘의 상태 기록하기")
col1, col2, col3 = st.columns(3)
with col1:
    record_date = st.date_input("날짜", datetime.date.today())
with col2:
    meal_type = st.selectbox("측정 시기", ["공복 (기상 직후)", "아침 식전", "아침 식후 2시간", "점심 식전", "점심 식후 2시간", "저녁 식전", "저녁 식후 2시간", "취침 전"])
with col3:
    blood_sugar = st.number_input("혈당 (mg/dL)", min_value=0, max_value=600, step=1)

# 시간대에 맞춰 약과 인슐린 질문을 각각 던집니다.
st.write("---")
st.write("💊 **복약 및 투여 체크**")

curr_pill = ""
curr_ins = ""

if "아침" in meal_type or "공복" in meal_type:
    curr_pill, curr_ins = m_pill, m_ins
elif "저녁" in meal_type or "취침" in meal_type:
    curr_pill, curr_ins = e_pill, e_ins

# 입력 UI 변수
pill_status = "해당 없음"
ins_status = "해당 없음"

if curr_pill or curr_ins:
    st.info("이 시간대에 설정된 처방이 있습니다. 정확히 체크해 주세요.")
    
    # 먹는 약이 설정되어 있다면 질문!
    if curr_pill:
        pill_status = st.radio(f"💊 **먹는 약:** [{curr_pill}] 드셨나요?", ["복용 완료", "미복용"], horizontal=True)
        
    # 인슐린이 설정되어 있다면 질문!
    if curr_ins:
        ins_status = st.radio(f"💉 **인슐린:** [{curr_ins}] 맞으셨나요?", ["투여 완료", "미투여"], horizontal=True)
else:
    st.write("이 시간대는 설정된 약이나 인슐린이 없습니다.")

if st.button("정밀 기록 저장하기", type="primary"):
    new_data = pd.DataFrame({
        "날짜": [str(record_date)],
        "측정 시기": [meal_type],
        "혈당 수치": [blood_sugar],
        "먹는약_상태": [pill_status],
        "인슐린_상태": [ins_status]
    })
    if os.path.exists(DATA_FILE):
        new_data.to_csv(DATA_FILE, mode='a', header=False, index=False, encoding='utf-8-sig')
    else:
        new_data.to_csv(DATA_FILE, mode='w', header=True, index=False, encoding='utf-8-sig')
    st.success("✅ 정밀 기록이 완벽하게 저장되었습니다!")

st.divider()

# ---- 4. 분리형 복약 순응도 분석 리포트 ----
if os.path.exists(DATA_FILE):
    df = pd.read_csv(DATA_FILE)
    st.subheader("🧠 복약 vs 인슐린 누락 위험도 분석")
    
    # 약을 안 먹었을 때와 인슐린을 안 맞았을 때를 각각 계산합니다.
    missed_pill = df[df['먹는약_상태'] == '미복용']
    missed_ins = df[df['인슐린_상태'] == '미투여']
    
    col_a, col_b = st.columns(2)
    
    if len(missed_pill) > 0:
        col_a.metric("💊 약을 건너뛰었을 때 평균 혈당", f"{int(missed_pill['혈당 수치'].mean())} mg/dL", "상승!", delta_color="inverse")
    else:
        col_a.metric("💊 약을 건너뛰었을 때 평균 혈당", "누락 기록 없음")
        
    if len(missed_ins) > 0:
        col_b.metric("💉 인슐린을 건너뛰었을 때 평균 혈당", f"{int(missed_ins['혈당 수치'].mean())} mg/dL", "위험!", delta_color="inverse")
    else:
        col_b.metric("💉 인슐린을 건너뛰었을 때 평균 혈당", "누락 기록 없음")
        
    st.divider()
    st.subheader("📋 전체 통합 기록부")
    st.dataframe(df, use_container_width=True) 
else:
    st.info("왼쪽 메뉴에서 처방을 먼저 설정하고 기록을 시작해 보세요!")