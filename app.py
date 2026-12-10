    st.session_state.screen = "start"

# ---------- 시작 화면 ----------
if st.session_state.screen == "start":
    st.markdown('<div class="main-title">💡 속담 이어말하기 게임</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-title">속담의 앞부분을 보고 뒷부분을 맞혀 보세요!</div>', unsafe_allow_html=True)

    st.markdown("### 🎮 게임 방법")
    st.markdown("""
    1. 속담의 앞부분을 읽고 뒷부분을 입력해요.
    2. 정답을 맞히면 1점을 얻어요.
    3. 어려우면 초성 힌트를 사용할 수 있어요. 힌트는 게임 전체에서 **2번** 사용할 수 있어요.
    4. 제한 시간 안에 최대한 많은 정답을 맞혀 보세요!
    """)

    seconds = st.slider("⏱️ 게임 제한 시간", min_value=30, max_value=300, value=120, step=10, format="%d초")
    st.info(f"선택한 제한 시간: **{seconds}초**")
    if st.button("🚀 게임 시작하기", type="primary", use_container_width=True):
        start_game(seconds, questions)
        st.rerun()

# ---------- 게임 화면 ----------
elif st.session_state.screen == "game":
    remaining = max(0, int(math.ceil(st.session_state.end_time - time.time())))
    q = current_question(questions)

    st.markdown("## 🎯 속담을 완성해 보세요!")

    c1, c2, c3 = st.columns(3)
    c1.metric("⭐ 현재 점수", f"{st.session_state.score}점")
    c2.metric("⏰ 남은 시간", f"{remaining}초")
    c3.metric("💡 힌트 사용", f"{st.session_state.hints_used}/{MAX_HINTS}회")

    st.progress(min(1.0, remaining / st.session_state.duration))

    if st.session_state.feedback and time.time() < st.session_state.feedback_until:
        if st.session_state.feedback == "correct":
            st.success("🎉 정답입니다! +1점")
        else:
            st.error("아쉽지만 오답입니다!")
        time.sleep(min(0.25, max(0, st.session_state.feedback_until - time.time())))
        st.rerun()

    if remaining <= 0:
        st.session_state.screen = "result"
        st.rerun()

    st.markdown(
        f'<div class="question-box"><div style="font-size:1rem;color:#64748b;">속담의 앞부분</div>'
        f'<div class="question-prefix">{q["prefix"]}</div></div>',
        unsafe_allow_html=True
    )

    if st.session_state.hint_text:
        st.markdown(f'<div class="hint-box">🔎 초성 힌트: <b>{st.session_state.hint_text}</b></div>', unsafe_allow_html=True)

    with st.form("answer_form", clear_on_submit=True):
        answer_input = st.text_input("속담의 뒷부분을 입력하세요", placeholder="정답을 입력해 보세요!")
        submitted = st.form_submit_button("정답 제출", type="primary", use_container_width=True)

    if submitted:
        if is_correct(answer_input, q["prefix"], q["answer"]):
            st.session_state.score += 1
            st.session_state.feedback = "correct"
            make_chime()
            st.balloons()
        else:
            st.session_state.feedback = "wrong"
        st.session_state.feedback_until = time.time() + 1.0
        st.session_state.position += 1
        st.session_state.hinted_this_question = False
        st.session_state.hint_text = ""
        time.sleep(1)
        st.session_state.feedback = None
        st.rerun()

    hint_disabled = (
        st.session_state.hints_used >= MAX_HINTS
        or st.session_state.hinted_this_question
    )
    if st.button("💡 초성 힌트 보기", disabled=hint_disabled, use_container_width=True):
        st.session_state.hints_used += 1
        st.session_state.hinted_this_question = True
        st.session_state.hint_text = consonants(q["answer"])
        st.rerun()

    if st.session_state.hinted_this_question:
        st.caption("이 문제에서는 이미 힌트를 사용했어요.")
    elif st.session_state.hints_used >= MAX_HINTS:
        st.caption("힌트를 모두 사용했어요.")

    st.caption("※ 문제를 모두 풀면 출제 순서를 새로 섞어 다시 출제합니다.")
    time.sleep(1)
    st.rerun()

# ---------- 결과 화면 ----------
elif st.session_state.screen == "result":
    st.balloons()
    st.markdown('<div class="main-title">🏆 게임 종료!</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="sub-title">최종 점수는 <b>{st.session_state.score}점</b>입니다.</div>', unsafe_allow_html=True)
    st.metric("사용한 힌트", f"{st.session_state.hints_used}/{MAX_HINTS}회")
    if st.button("🔄 다시 도전하기", type="primary", use_container_width=True):
        st.session_state.screen = "start"
        st.rerun()
