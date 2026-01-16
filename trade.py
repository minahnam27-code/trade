import streamlit as st 
import pandas as pd 
import numpy as np 
import matplotlib.pyplot as plt 
import seaborn as sns 

# 1. 한글 폰트 설정
plt.rcParams['font.family'] = 'Malgun Gothic' 
plt.rcParams['axes.unicode_minus'] = False

# 페이지 레이아웃 넓게 설정
st.set_page_config(layout="wide")

st.title("📊 2025년 12월 제약 수출 통계 분석 (HS:3006)")

file_path = "품목 수출입 총괄 K-stat 수출입 무역통계.xls"

try: 
    # 2. 데이터 로드 및 정제
    raw_df = pd.read_excel(file_path)
    df = raw_df.iloc[4:].copy()
    df.columns = [
        '순번', '코드', '품목명', 
        '2024_수출금액', '2024_수출증감률', '2024_수입금액', '2024_수입증감률', '2024_교역',
        '2025_수출금액', '2025_수출증감률', '2025_수입금액', '2025_수입증감률', '2025_교역'
    ]
    df = df.dropna(subset=['코드', '품목명'])
    df = df[~df['품목명'].str.contains('총계', na=False)]

    # 숫자형 변환
    target_cols = ['2024_수출금액', '2024_수입금액', '2025_수출금액', '2025_수입금액']
    for col in target_cols:
        df[col] = pd.to_numeric(df[col].astype(str).str.replace(',', ''), errors='coerce')

    # --- 추가: 최다 수출 품목 하이라이트 ---
    st.subheader("🏆 금월 최다 수출 기록")
    max_export_row = df.loc[df['2025_수출금액'].idxmax()]
    
    col_a, col_b, col_c = st.columns(3)
    col_a.metric("최다 수출 품목명", max_export_row['품목명'])
    col_b.metric("품목 코드", max_export_row['코드'])
    col_c.metric("수출 금액", f"{int(max_export_row['2025_수출금액']):,} 천불")
    st.divider()

    # 3. 시각화 및 상세 설명 레이아웃 분리
    st.subheader("📈 품목 코드별 데이터 비교")
    selected_col = st.selectbox("분석할 항목을 선택하세요:", target_cols)

    # 화면을 6:4 비율로 분할
    left_col, right_col = st.columns([6, 4])

    with left_col:
        # 그래프 크기 및 가독성 설정
        fig, ax = plt.subplots(figsize=(10, 8))
        top_n = df.nlargest(12, selected_col)
        
        # 상품이름 대신 '코드'를 y축으로 사용
        sns.barplot(data=top_n, x=selected_col, y='코드', ax=ax, palette='viridis')
        
        plt.title(f"[{selected_col}] 상위 12개 코드 현황", fontsize=18)
        plt.xlabel("금액 (천불)", fontsize=12)
        plt.ylabel("HS 품목 코드", fontsize=12)
        plt.yticks(fontsize=13, fontweight='bold')
        
        # 막대 끝에 금액 표시
        for i, v in enumerate(top_n[selected_col]):
            ax.text(v, i, f' {int(v):,}', va='center', fontsize=11, fontweight='bold')
            
        st.pyplot(fig)

    with right_col:
        st.markdown("### 🔍 품목 코드 상세 설명")
        st.info("그래프에 표시된 품목 코드의 실제 이름입니다.")
        
        # 설명을 표 형태로 깔끔하게 표시
        description_df = top_n[['코드', '품목명']].reset_index(drop=True)
        # 인덱스를 1부터 시작하게 변경
        description_df.index = description_df.index + 1
        
        # 큰 표로 렌더링
        st.table(description_df)

except Exception as e:
    st.error(f"❌ 오류 발생: {e}")