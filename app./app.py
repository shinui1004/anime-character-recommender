import streamlit as st
from groq import Groq
import json
import os

# 1. 페이지 기본 설정
st.set_page_config(page_title="취향 저격 애니 캐릭터 추천소", page_icon="✨", layout="wide")

# 2. 직접 선별한 캐릭터 데이터베이스 (여기에 원하는 캐릭터와 이미지 경로를 추가하세요!)
CHARACTER_DB = [
    {
        "id": "reze",
        "name": "레제 (체인소 맨)",
        "image": "app./images/reze.jpg",
        "tags": "신비로움, 장난기, 치명적, 다크 판타지, 반전 매력, 숏컷, 보라색 눈",
        "desc": "평소에는 카페에서 일하는 다정하고 장난기 많은 소녀지만, 사실은 강력한 폭탄의 악마라는 반전을 가진 캐릭터입니다."
    },
    {
        "id": "pikachu",
        "name": "피카츄 (포켓몬스터)",
        "image": "app./images/pikachu.jpg",
        "tags": "귀여움, 활발함, 의리, 모험, 노란색, 힐링, 동물형, 파트너",
        "desc": "언제나 주인공 곁을 지키는 최고의 파트너로, 밝고 긍정적인 에너지를 주는 귀엽고 듬직한 캐릭터입니다."
    },
    {
        "id": "gojo",
        "name": "마키마 (체인소 맨)",
        "image": "app./images/makima.jpg",
        "tags": "최강자, 능글맞음, 빨간 머리, 매력적인 눈, 현대 판타지",
        "desc": "직장 상사, 지배의 악마."
    }
]

# 3. 사이드바 UI 구성 (첨부 이미지 스타일 반영)
with st.sidebar:
    st.header("🔑 기본 설정")
    api_key = st.text_input("Groq API Key를 입력하세요", type="password", placeholder="gsk_...")
    
    model_choice = st.selectbox(
        "사용할 AI 모델 선택",
        ["openai/gpt-oss-20b", "openai/gpt-oss-120b", "llama-3.1-8b-instant"]
    )
    
    st.divider()
    st.header("🎭 추천 가이드")
    st.info("좋아하는 성격, 외모, 분위기, 장르 등을 자유롭게 말해보세요. 선별된 캐릭터 중 가장 잘 어울리는 캐릭터를 찾아드립니다!")
    
    if st.button("🗑️ 대화 내용 초기화", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# 4. 메인 화면 타이틀
st.title("✨ 취향 저격 애니 캐릭터 추천 AI")
st.caption("🚀 Powered by Groq LPU System | 나만의 최애 캐릭터 찾기")

# 5. 대화 기록 초기화
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "안녕하세요! 어떤 스타일의 캐릭터를 좋아하시나요? 성격, 외모, 분위기 등 취향을 말씀해 주시면 딱 맞는 캐릭터를 추천해 드릴게요! 🎨",
            "image": None,
            "char_name": None
        }
    ]

# 6. 기존 대화 내용 화면에 출력
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        if msg.get("char_name"):
            st.subheader(f"🎯 추천 캐릭터: {msg['char_name']}")
        if msg.get("image") and os.path.exists(msg["image"]):
            st.image(msg["image"], width=300)
        st.markdown(msg["content"])

# 7. 사용자 입력 처리 및 Groq AI 호출
if prompt := st.chat_input("취향을 입력하세요... (예: 평소엔 다정하지만 반전 매력이 있는 캐릭터 추천해 줘)"):
    # 사용자 메시지 추가 및 출력
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    if not api_key:
        st.warning("👈 왼쪽 사이드바에 Groq API Key를 먼저 입력해주세요!")
        st.stop()

    # AI에게 전달할 캐릭터 목록 텍스트 생성
    char_list_str = json.dumps(
        [{"id": c["id"], "name": c["name"], "tags": c["tags"], "desc": c["desc"]} for c in CHARACTER_DB],
        ensure_ascii=False
    )

    system_prompt = f"""
    너는 사용자의 취향을 분석해 아래 제공된 [캐릭터 목록] 중에서 가장 잘 어울리는 캐릭터 1명을 추천하는 전문가야.
    반드시 목록에 있는 캐릭터 중 하나만 선택해야 해.
    
    [캐릭터 목록]
    {char_list_str}
    
    응답은 반드시 아래 JSON 형식으로만 출력해. 다른 말은 절대 덧붙이지 마:
    {{
        "selected_id": "선택한 캐릭터의 id",
        "reason": "사용자의 취향과 연결 지어 친절하고 매력적으로 작성한 추천 이유 (한국어)"
    }}
    """

    with st.chat_message("assistant"):
        with st.spinner("취향에 맞는 캐릭터를 찾는 중..."):
            try:
                client = Groq(api_key=api_key)
                response = client.chat.completions.create(
                    model=model_choice,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": prompt}
                    ],
                    response_format={"type": "json_object"},
                    temperature=0.7
                )
                
                # AI 응답 파싱
                result = json.loads(response.choices[0].message.content)
                selected_id = result.get("selected_id")
                reason = result.get("reason")
                
                # DB에서 선택된 캐릭터 정보 찾기
                matched_char = next((c for c in CHARACTER_DB if c["id"] == selected_id), None)
                
                if matched_char:
                    st.subheader(f"🎯 추천 캐릭터: {matched_char['name']}")
                    if os.path.exists(matched_char["image"]):
                        st.image(matched_char["image"], width=300)
                    else:
                        st.caption(f"⚠️ 이미지 파일을 찾을 수 없습니다: `{matched_char['image']}`")
                    st.markdown(reason)
                    
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": reason,
                        "image": matched_char["image"],
                        "char_name": matched_char["name"]
                    })
                else:
                    st.markdown(reason)
                    st.session_state.messages.append({"role": "assistant", "content": reason})
                    
            except Exception as e:
                st.error(f"오류가 발생했습니다: {e}")
