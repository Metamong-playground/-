import streamlit as st
import pandas as pd
from datetime import datetime, date
import os
import json
import hashlib

# 페이지 기본 설정
st.set_page_config(page_title="우리 반 비밀 타임캡슐 🔒", page_icon="⏳", layout="centered")

DATA_FILE = "secret_timecapsule.csv"
STUDENTS_FILE = "students_list.json"

# Streamlit Secrets에 설정된 비밀번호를 우선 사용하고, 없으면 기본값 "0414" 사용
CURRENT_ADMIN_PW = str(st.secrets.get("ADMIN_PASSWORD", "0414"))
ADMIN_PW_HASH = hashlib.sha256(CURRENT_ADMIN_PW.encode("utf-8")).hexdigest()

def check_password(input_pw):
    return hashlib.sha256(input_pw.strip().encode("utf-8")).hexdigest() == ADMIN_PW_HASH

# --- 데이터 및 명단 관리 함수 ---
def load_students():
    if os.path.exists(STUDENTS_FILE):
        with open(STUDENTS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_students(students_list):
    with open(STUDENTS_FILE, "w", encoding="utf-8") as f:
        json.dump(students_list, f, ensure_ascii=False, indent=2)

def load_messages():
    if os.path.exists(DATA_FILE):
        return pd.read_csv(DATA_FILE)
    return pd.DataFrame(columns=["작성일시", "보내는사람", "받는사람", "메시지"])

def save_message(sender, receiver, message):
    df = load_messages()
    new_row = pd.DataFrame([{
        "작성일시": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "보내는사람": sender if sender.strip() else "익명의 친구",
        "받는사람": receiver,
        "메시지": message
    }])
    df = pd.concat([df, new_row], ignore_index=True)
    df.to_csv(DATA_FILE, index=False, encoding="utf-8-sig")

def reset_all_data(keep_students=False):
    if os.path.exists(DATA_FILE):
        os.remove(DATA_FILE)
    if not keep_students and os.path.exists(STUDENTS_FILE):
        os.remove(STUDENTS_FILE)

# --- 상단 타이틀 및 단순 화면 갱신 버튼 ---
title_col, refresh_col = st.columns([4, 1])
with title_col:
    st.title("⏳ 우리 반 비밀 타임캡슐")
with refresh_col:
    st.write("")
    if st.button("🔄 새로고침", help="최신 명단과 편지 개수를 불러옵니다", use_container_width=True):
        st.rerun()

st.info("💡 한 번 타임캡슐에 넣은 글은 **봉인 처리되어 친구들도, 작성자도 다시 볼 수 없습니다.** 솔직하고 따뜻한 마음을 남겨주세요!")

tab1, tab2 = st.tabs(["✍️ 편지 쓰기", "🔑 관리자 전용 (명단 관리 및 열람)"])

# ==========================================
# [탭 1] 학생 작성 화면 (완전 비공개 봉인)
# ==========================================
with tab1:
    students = load_students()
    
    if not students:
        st.warning("📋 아직 등록된 대상이 없습니다. 관리자(선생님)가 명단을 추가하면 편지를 쓸 수 있어요!")
    else:
        target = st.selectbox("누구에게 하고 픈 말을 남길까요?", students)
        
        with st.form("secret_capsule_form", clear_on_submit=True):
            sender = st.text_input("내 이름 (비워두면 '익명의 친구'로 저장됩니다)", placeholder="예: 홍길동")
            
            message = st.text_area(
                f"💌 {target}에게 하고 픈 말:",
                height=180,
                placeholder=f"{target}에게 전하고 싶은 이야기를 적어주세요. 저장하는 순간 비밀 봉인됩니다!"
            )
            
            submitted = st.form_submit_button("🔒 타임캡슐에 넣고 봉인하기", use_container_width=True)
            
            if submitted:
                if not message.strip():
                    st.warning("하고 픈 말을 먼저 적어주세요!")
                else:
                    save_message(sender, target, message.strip())
                    st.balloons()
                    st.success(f"✅ **{target}**에게 보낼 메시지가 타임캡슐 속에 완전히 봉인되었습니다!")

    total_msgs = len(load_messages())
    st.caption(f"📦 현재 타임캡슐에 봉인된 편지: 총 **{total_msgs}통** (내용은 관리자만 확인할 수 있습니다)")

# ==========================================
# [탭 2] 관리자 전용 화면 (비밀번호: 0414)
# ==========================================
with tab2:
    st.subheader("🔐 관리자 인증")
    pw_input = st.text_input("관리자 비밀번호를 입력하세요", type="password", placeholder="비밀번호 입력 후 Enter")
    
    if pw_input:
        if check_password(pw_input):
            auth_col1, auth_col2 = st.columns([4, 1])
            with auth_col1:
                st.success("✅ 관리자 인증되었습니다.")
            with auth_col2:
                if st.button("🔄 최신화", key="admin_refresh", use_container_width=True):
                    st.rerun()
            
            # --- 1. 명단 관리 구역 ---
            st.markdown("### 👥 1. 대상 명단 직접 추가하기")
            st.caption("여기에 추가한 이름만 '누구에게 하고 픈 말을 남길까요?' 목록에 나타납니다. 쉼표(,)로 여러 명을 한 번에 넣을 수도 있습니다.")
            current_students = load_students()
            
            col1, col2 = st.columns([3, 1])
            with col1:
                new_names_input = st.text_input("추가할 이름 입력", placeholder="예: 김민수, 이서연, 박도윤", label_visibility="collapsed")
            with col2:
                if st.button("➕ 명단 추가", use_container_width=True):
                    names_to_add = [n.strip() for n in new_names_input.split(",") if n.strip()]
                    if not names_to_add:
                        st.warning("추가할 이름을 입력해 주세요.")
