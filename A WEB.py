import streamlit as st
from streamlit_mic_recorder import mic_recorder
import google.generativeai as genai
from gtts import gTTS
import io
import json

# 1. 앱 기본 설정 및 제미나이 연결
st.set_page_config(page_title="제미나이 링고", page_icon="🦉", layout="centered")
GEMINI_API_KEY =st.secrets["GEMINI_API_KEY"]

if "여기에_" not in GEMINI_API_KEY and GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

# 2. 데이터 저장소 초기화
if "score" not in st.session_state: st.session_state.score = 0
if "hearts" not in st.session_state: st.session_state.hearts = 5
if "current_ai_quiz" not in st.session_state: st.session_state.current_ai_quiz = None
if "quiz_submitted" not in st.session_state: st.session_state.quiz_submitted = False

# 3. 사이드바 메뉴 구성
st.sidebar.title("🦉 메뉴 선택")
menu = st.sidebar.radio("원하는 학습을 골라보세요:", ["📝 AI 무한 퀴즈 풀기", "🎤 AI 스피킹 발음 연습"])

st.title("🦉 제미나이 링고 (v5.2)")
c1, c2 = st.columns(2)
c1.metric(label="🔥 내 점수", value=f"{st.session_state.score} XP")
c2.metric(label="❤️ 남은 목숨", value="❤️ " * st.session_state.hearts)
st.markdown("---")

# 목숨 체크 및 게임 오버
if st.session_state.hearts <= 0:
    st.error("😭 하트를 모두 잃었습니다!")
    if st.button("하트 충전하고 재도전"):
        st.session_state.hearts = 5
        st.session_state.score = 0
        st.session_state.current_ai_quiz = None
        st.rerun()

# ----------------- [메뉴 1: AI 무한 퀴즈 풀기] -----------------
elif menu == "📝 AI 무한 퀴즈 풀기":
    if st.session_state.current_ai_quiz is None:
        with st.spinner("🤖 제미나이가 한국어 퀴즈를 출제하는 중..."):
            try:
                model = genai.GenerativeModel('gemini-2.5-flash')
                prompt = """
                실제 미국인들이 자주 쓰는 생생한 원어민 영어 표현(이디엄, 슬랭, 회화 패턴 등)에 대한 객관식 퀴즈를 1개 만들어줘.
                조건 1. question(문제 설명)과 options(선택지), hint(해설)는 반드시 '한글'로 작성해줘.
                조건 2. 정답(answer)은 선택지 중 하나 and 완벽히 일치하는 한글 문자열이어야 해.
                반드시 아래 JSON 양식으로만 답하고 다른 말은 하지마.
                {"question": "예시: 'under the weather'의 진짜 뜻은 무엇일까요?", "options": ["몸 상태가 좋지 않다", "날씨를 조사하다", "기분이 매우 좋다"], "answer": "몸 상태가 좋지 않다", "hint": "과거 선원들이 배멀미를 할 때 날씨를 피해 선실 아래로 내려간 데서 유래한 표현입니다."}
                """
                response = model.generate_content(prompt)
                txt = response.text.strip().replace("```json", "").replace("```", "")
                st.session_state.current_ai_quiz = json.loads(txt)
                st.session_state.quiz_submitted = False
                st.rerun()
            except Exception as e:
                st.error(f"오류 발생: {e}")

    if st.session_state.current_ai_quiz:
        quiz = st.session_state.current_ai_quiz
        st.subheader("🎯 제미나이 실시간 퀴즈")
        st.write(f"**Q. {quiz['question']}**")
        
        choice = st.radio("정답 선택:", quiz['options'], index=None, disabled=st.session_state.quiz_submitted)
        
        if not st.session_state.quiz_submitted:
            if st.button("정답 제출 🦉"):
                if choice is None:
                    st.warning("보기를 선택해 주세요!")
                else:
                    st.session_state.quiz_submitted = True
                    if choice == quiz['answer']:
                        st.success("🎉 정답입니다! (+10 XP)")
                        st.info(f"💡 해설: {quiz['hint']}")
                        st.session_state.score += 10
                    else:
                        st.error(f"❌ 오답입니다! 정답은 [{quiz['answer']}] 입니다.")
                        st.info(f"💡 해설: {quiz['hint']}")
                        st.session_state.hearts -= 1
                    st.button("다음 AI 문제 생성하기 ➡️")
        else:
            if st.button("다음 AI 문제 생성하기 ➡️"):
                st.session_state.current_ai_quiz = None
                st.session_state.quiz_submitted = False
                st.rerun()

# ----------------- [메뉴 2: AI 스피킹 발음 연습 (원어민 듣기 추가)] -----------------
elif menu == "🎤 AI 스피킹 발음 연습":
    st.subheader("🎤 제미나이 발음 정확도 분석")
    target_sentence = "Can I get an iced Americano"
    st.info(f"🗣️ 따라 할 문장: **{target_sentence}**")
    
    # 🔊 [새로운 기능] 원어민 발음 듣기 오디오 플레이어 추가
    st.write("🎵 **원어민의 정확한 발음을 먼저 들어보세요:**")
    try:
        # gTTS를 이용해 목표 문장을 미국 영어('en') 음성으로 변환
        tts = gTTS(text=target_sentence, lang='en', tld='com')
        audio_fp = io.BytesIO()
        tts.write_to_fp(audio_fp)
        # 생성된 원어민 음성을 플레이어로 바로 출력
        st.audio(audio_fp.getvalue(), format="audio/mp3")
    except Exception as e:
        st.error(f"원어민 오디오 생성 중 오류: {e}")
        
    st.markdown("---")
    st.write("▼ 발음을 듣고 아래 버튼을 눌러 녹음하세요.")
    
    audio = mic_recorder(
        start_prompt="🔴 버튼 누르고 말하기 (녹음 시작)",
        stop_prompt="🟩 말하기 완료 (녹음 끝내고 분석하기)",
        key='recorder'
    )
    
    if audio is None:
        st.caption("※ 원어민 음성을 재생해 귀로 익힌 후 녹음을 시작해 보세요!")
    
    if audio:
        st.write(" 내 녹음본 확인:")
        st.audio(audio['bytes'])
        
        with st.spinner("🤖 [분석 중] 제미나이가 내 발음을 정밀하게 분석하고 있습니다..."):
            try:
                model = genai.GenerativeModel('gemini-2.5-flash')
                audio_data = {'mime_type': 'audio/wav', 'data': audio['bytes']}
                
                prompt = f"""
                제공된 오디오 파일은 사용자가 '{target_sentence}'라는 문장을 읽은 녹음본이야.
                이 오디오에서 사용자가 말한 영어를 그대로 텍스트로 받아적어줘. 
                부가설명 없이 오직 받아적은 영어 문장 딱 한 줄만 텍스트로 출력해줘.
                """
                
                response = model.generate_content([prompt, audio_data])
                user_speech = response.text.strip().replace(".", "").replace(",", "").replace("'", "")
                
                st.markdown("---")
                st.write(f"🤖 **제미나이가 인지한 내 발음:** `{user_speech}`")
                
                if user_speech.lower() == target_sentence.lower():
                    st.success("🎉 완벽한 발음입니다! 제미나이가 100% 알아들었습니다! (+20 XP)")
                    st.session_state.score += 20
                    st.balloons()
                else:
                    st.error("❌ 발음이 다소 부정확합니다. 다시 한번 또박또박 말씀해 보세요!")
                    st.session_state.hearts -= 1
                    st.button("다시 시도", on_click=st.rerun)
            except Exception as e:
                st.error(f"발음 분석 중 오류 발생: {e}")