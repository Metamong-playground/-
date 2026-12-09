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

# 관리자 비밀번호("6767") 암호화 해시값 (코드가 공개되어도 비밀번호 노출 방지)
ADMIN_PW_HASH = "e629fa6598d732768f7c726b4b621285f9c3b85303900aa912017db7617d8bdb"

def check_password(input_pw):
    return hashlib.sha256(input_pw.encode("utf-8")).hexdigest() == ADMIN_PW_HASH

# --- 데이터 및 명단 관리 함수 ---
def load_students():
    if os.path.exists(STUDENTS_FILE):
        with open(STUDENTS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    # 기본 명단 없이 완전히 빈 상태로 시작 (관리자만 직접 추가)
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

# --- UI 구성 ---
st.title("⏳ 우리 반 비밀 타임캡슐")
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
# [탭 2] 관리자 전용 화면 (비밀번호 6767 인증)
# ==========================================
with tab2:
    st.subheader("🔐 관리자 인증")
    pw_input = st.text_input("관리자 비밀번호를 입력하세요", type="password", placeholder="비밀번호 입력")
    
    if pw_input:
        if check_password(pw_input):
            st.success("✅ 관리자 인증되었습니다.")
            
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
                    else:
                        added = []
                        for name in names_to_add:
                            if name not in current_students:
                                current_students.append(name)
                                added.append(name)
                        if added:
                            save_students(current_students)
                            st.success(f"추가 완료: {', '.join(added)}")
                            st.rerun()
                        else:
                            st.warning("이미 모두 명단에 등록된 이름입니다.")
            
            # 등록된 명단 확인 및 삭제
            if current_students:
                with st.expander(f"현재 등록된 명단 보기 및 삭제 (총 {len(current_students)}명)"):
                    st.write(", ".join(current_students))
                    del_name = st.selectbox("삭제할 이름 선택", ["선택하세요"] + current_students)
                    if st.button("🗑️ 선택한 이름 삭제"):
                        if del_name != "선택하세요":
                            current_students.remove(del_name)
                            save_students(current_students)
                            st.success(f"'{del_name}' 삭제 완료!")
                            st.rerun()
            else:
                st.info("현재 등록된 명단이 0명입니다. 위 입력칸에서 이름을 추가해 주세요.")

            st.divider()

            # --- 2. 봉인된 편지 열람 및 백업 구역 ---
            st.markdown("### 📬 2. 타임캡슐 편지 열람 및 백업")
            df = load_messages()
            
            if df.empty:
                st.info("아직 작성된 편지가 없습니다.")
            else:
                st.markdown("**📊 대상별 받은 편지 현황**")
                counts = df["받는사람"].value_counts().reset_index()
                counts.columns = ["받는 사람", "받은 편지 수"]
                st.dataframe(counts, use_container_width=True, hide_index=True)
                
                csv_data = df.to_csv(index=False).encode("utf-8-sig")
                st.download_button(
                    label="📥 전체 편지 엑셀(CSV) 파일로 백업하기",
                    data=csv_data,
                    file_name=f"우리반_타임캡슐_{date.today()}.csv",
                    mime="text/csv",
                    use_container_width=True
                )
                
                st.markdown("---")
                
                filter_target = st.selectbox("누구에게 온 편지를 볼까요?", ["전체 보기"] + current_students)
                view_df = df if filter_target == "전체 보기" else df[df["받는사람"] == filter_target]
                
                st.write(f"총 **{len(view_df)}통**의 편지가 있습니다.")
                for _, row in view_df.iterrows():
                    with st.container(border=True):
                        st.markdown(f"#### 💌 {row['받는사람']}에게 하고 픈 말")
                        st.write(row['메시지'])
                        st.caption(f"From. {row['보내는사람']} | 작성시간: {row['작성일시']}")
        else:
            st.error("❌ 비밀번호가 일치하지 않습니다. 관리자만 열람할 수 있습니다.")
