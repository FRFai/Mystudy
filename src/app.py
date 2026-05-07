"""
SmartTA 智能教学助手 - Streamlit 主界面

运行方式：streamlit run src/app.py
"""
import streamlit as st
import sys
from pathlib import Path

# 将项目根目录加入 Python 路径
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from src.database import DatabaseManager
from src.vector_store import VectorStoreManager
from src.rag_engine import RAGEngine
from src.evaluator import Evaluator
from src.document_loader import load_file, load_text, get_chunk_stats
from src.config import SAMPLE_DATA_DIR

# ==================== 页面配置 ====================
st.set_page_config(
    page_title="SmartTA 智能教学助手",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ==================== 初始化会话状态 ====================
def init_session_state():
    """初始化 Streamlit session_state"""
    if "db" not in st.session_state:
        st.session_state.db = DatabaseManager()
    if "vs" not in st.session_state:
        st.session_state.vs = VectorStoreManager()
    if "api_key" not in st.session_state:
        st.session_state.api_key = ""
    if "rag" not in st.session_state:
        st.session_state.rag = None
    if "evaluator" not in st.session_state:
        st.session_state.evaluator = None
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "quiz_count" not in st.session_state:
        st.session_state.quiz_count = 3

init_session_state()


# ==================== 侧边栏 ====================
with st.sidebar:
    st.title("🎓 SmartTA")
    st.markdown("---")

    # API Key 配置
    st.subheader("🔑 API 配置")
    api_key = st.text_input(
        "DeepSeek API Key",
        type="password",
        value=st.session_state.api_key,
        placeholder="sk-...",
        help="在 platform.deepseek.com 获取",
    )
    if api_key != st.session_state.api_key:
        st.session_state.api_key = api_key
        st.session_state.rag = RAGEngine(api_key=api_key)
        st.session_state.evaluator = Evaluator(api_key=api_key)
        if api_key:
            st.success("✅ API Key 已设置")
        else:
            st.warning("⚠️ 请输入 API Key")

    st.markdown("---")

    # 向量库状态
    st.subheader("📚 资料库状态")
    doc_count = st.session_state.vs.count()
    st.metric("文档块数量", doc_count)

    sources = st.session_state.vs.get_sources()
    if sources:
        with st.expander("已加载的资料"):
            for s in sources:
                st.caption(f"📄 {Path(s).name}")

    st.markdown("---")

    # 快捷操作
    st.subheader("⚡ 快捷操作")
    if st.button("🔄 重置对话", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    if st.button("📥 导入示例资料", use_container_width=True):
        with st.spinner("正在导入示例课程资料..."):
            sample_file = SAMPLE_DATA_DIR / "python_basics.md"
            if sample_file.exists():
                chunks = load_file(sample_file)
                st.session_state.vs.add_documents(chunks)
                stats = get_chunk_stats(chunks)
                st.session_state.db.save_document(
                    "python_basics.md", stats["total_chunks"]
                )
                st.success(f"✅ 已导入 {stats['total_chunks']} 个文档块")
                st.rerun()
            else:
                st.error("❌ 示例文件不存在")

    st.markdown("---")
    st.caption("v1.0 | Powered by DeepSeek + LangChain")


# ==================== 标签页 ====================
tab1, tab2, tab3, tab4 = st.tabs([
    "💬 智能问答",
    "📝 自动出题",
    "📊 学习看板",
    "⚙️ 资料管理",
])

# ============================================================
# Tab 1: 智能问答
# ============================================================
with tab1:
    st.header("💬 智能问答")
    st.caption("基于课程资料回答问题，AI 助教自动标注参考来源")

    # 检查 API Key
    if not st.session_state.api_key:
        st.warning("⚠️ 请先在左侧边栏设置 DeepSeek API Key")
        st.stop()

    # 检查向量库是否有内容
    if st.session_state.vs.count() == 0:
        st.info(
            "📚 资料库为空，请先在「资料管理」标签页上传课程资料，"
            "或点击侧边栏的「导入示例资料」"
        )

    # 渲染聊天历史
    chat_container = st.container()
    with chat_container:
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])
                if "sources" in msg and msg["sources"]:
                    st.caption(f"📎 来源: {', '.join(msg['sources'])}")
                if "score" in msg and msg["score"]:
                    st.caption(
                        f"⭐ 综合评分: {msg['score']['overall']:.1f}/5 "
                        f"(相关: {msg['score']['relevance']:.1f}/5 "
                        f"忠实: {msg['score']['faithfulness']:.1f}/5 "
                        f"完整: {msg['score']['completeness']:.1f}/5)"
                    )

    # 聊天输入
    if prompt := st.chat_input("输入你的学习问题..."):
        # 显示用户消息
        with st.chat_message("user"):
            st.markdown(prompt)
        st.session_state.messages.append({"role": "user", "content": prompt})

        # 生成回答
        with st.chat_message("assistant"):
            with st.spinner("🔍 正在检索资料..."):
                # 1. 检索相关文档
                search_results = st.session_state.vs.similarity_search(prompt, k=3)

            # 2. RAG 问答
            if st.session_state.rag is None:
                st.session_state.rag = RAGEngine(api_key=st.session_state.api_key)

            with st.spinner("🤔 正在生成回答..."):
                result = st.session_state.rag.ask_with_context(prompt, search_results)

            # 3. 显示回答
            st.markdown(result["answer"])

            sources = result["sources"]
            if sources:
                st.caption(f"📎 参考来源: {', '.join(sources)}")

            # 4. 自动评估
            with st.spinner("📊 正在评估回答质量..."):
                if st.session_state.evaluator is None:
                    st.session_state.evaluator = Evaluator(
                        api_key=st.session_state.api_key
                    )

                scores = st.session_state.evaluator.evaluate(
                    prompt, result["answer"], result["context_used"]
                )
                st.caption(
                    f"⭐ 综合评分: {scores['overall']:.1f}/5 "
                    f"(相关性: {scores['relevance']:.1f}/5 "
                    f"忠实性: {scores['faithfulness']:.1f}/5 "
                    f"完整性: {scores['completeness']:.1f}/5)"
                )
                if scores["reason"]:
                    st.caption(f"📝 {scores['reason']}")

            # 5. 用户反馈按钮
            col1, col2, col3, col4, col5 = st.columns(5)
            with col1:
                if st.button("😠 1", key=f"fb1_{len(st.session_state.messages)}"):
                    _rate_answer(1, prompt, result, scores)
            with col2:
                if st.button("😞 2", key=f"fb2_{len(st.session_state.messages)}"):
                    _rate_answer(2, prompt, result, scores)
            with col3:
                if st.button("😐 3", key=f"fb3_{len(st.session_state.messages)}"):
                    _rate_answer(3, prompt, result, scores)
            with col4:
                if st.button("😊 4", key=f"fb4_{len(st.session_state.messages)}"):
                    _rate_answer(4, prompt, result, scores)
            with col5:
                if st.button("🤩 5", key=f"fb5_{len(st.session_state.messages)}"):
                    _rate_answer(5, prompt, result, scores)

            # 6. 保存到会话状态
            st.session_state.messages.append({
                "role": "assistant",
                "content": result["answer"],
                "sources": sources,
                "score": scores,
            })

            # 7. 保存到数据库
            conv_id = st.session_state.db.save_conversation(
                prompt, result["answer"], result["context_used"],
                ", ".join(sources)
            )
            st.session_state.db.save_evaluation(
                conv_id,
                scores["relevance"],
                scores["faithfulness"],
                scores["completeness"],
                scores["overall"],
                scores["reason"],
            )


def _rate_answer(rating, question, result, scores):
    """记录用户反馈"""
    conv_id = st.session_state.db.save_conversation(
        question, result["answer"], result["context_used"],
        ", ".join(result["sources"])
    )
    st.session_state.db.save_feedback(conv_id, rating, "")
    st.session_state.db.save_evaluation(
        conv_id,
        scores["relevance"],
        scores["faithfulness"],
        scores["completeness"],
        scores["overall"],
        scores["reason"],
    )
    st.toast(f"感谢反馈！评分: {rating}/5", icon="👍")


# ============================================================
# Tab 2: 自动出题
# ============================================================
with tab2:
    st.header("📝 自动出题")
    st.caption("基于课程资料自动生成测验题目，巩固学习效果")

    if not st.session_state.api_key:
        st.warning("⚠️ 请先在左侧边栏设置 DeepSeek API Key")
        st.stop()

    # 选择出题配置
    col1, col2 = st.columns([1, 1])
    with col1:
        quiz_type = st.selectbox(
            "题目类型",
            ["选择题", "填空题", "简答题"],
            index=0,
        )
    with col2:
        quiz_count = st.number_input(
            "题目数量",
            min_value=1,
            max_value=5,
            value=st.session_state.quiz_count,
        )
        st.session_state.quiz_count = quiz_count

    # 获取资料上下文
    vs = st.session_state.vs
    docs_in_store = vs.count()

    if docs_in_store == 0:
        st.info("📚 资料库为空，请先在「资料管理」上传课程资料")
        st.stop()

    # 选题范围
    topics = vs.get_sources()
    topic = st.selectbox("选题范围", ["全部"] + topics) if topics else "全部"

    if st.button("🎯 生成题目", type="primary", use_container_width=True):
        with st.spinner("🤖 AI 正在出题..."):
            # 从向量库中采样相关内容作为出题依据
            search_results = vs.similarity_search(
                f"{quiz_type} 核心知识点", k=5
            )
            docs = search_results.get("documents", [[]])[0]
            context = "\n\n".join(docs) if docs else ""

            if not context:
                st.error("无法获取资料内容")
                st.stop()

            # 生成题目
            if st.session_state.rag is None:
                st.session_state.rag = RAGEngine(api_key=st.session_state.api_key)

            questions = st.session_state.rag.generate_quiz(
                context, quiz_type, quiz_count
            )

            if not questions:
                st.error("出题失败，请重试")
                st.stop()

            # 显示题目
            for i, q in enumerate(questions):
                with st.container():
                    st.markdown(f"### 第 {i + 1} 题（{q.get('type', quiz_type)}）")
                    st.markdown(q.get("question", ""))

                    # 选择题：显示选项
                    if q.get("options"):
                        for opt in q["options"]:
                            st.markdown(opt)

                    # 用户作答
                    if quiz_type == "选择题":
                        user_answer = st.text_input(
                            f"输入你的答案 (A/B/C/D)",
                            key=f"quiz_{i}",
                        )
                    elif quiz_type == "填空题":
                        user_answer = st.text_input(
                            f"输入答案",
                            key=f"quiz_{i}",
                        )
                    else:
                        user_answer = st.text_area(
                            f"输入你的回答",
                            key=f"quiz_{i}",
                            height=100,
                        )

                    # 查看答案
                    if st.button(f"📖 查看答案", key=f"show_{i}"):
                        st.success(f"**正确答案**: {q.get('answer', '')}")
                        st.info(f"**解析**: {q.get('explanation', '')}")

                        # 记录测验结果
                        if user_answer:
                            is_correct = user_answer.strip().upper() == q.get("answer", "").strip().upper()
                            st.session_state.db.save_quiz_result(
                                q.get("question", ""),
                                q.get("answer", ""),
                                user_answer,
                                int(is_correct),
                                topic,
                                quiz_type,
                            )

                    st.markdown("---")


# ============================================================
# Tab 3: 学习看板
# ============================================================
with tab3:
    st.header("📊 学习看板")
    st.caption("查看学习数据和分析统计")

    db = st.session_state.db
    stats = db.get_dashboard_stats()

    # 指标卡片
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("💬 问答总数", stats.get("total_qa", 0))
    with col2:
        st.metric("📚 资料数量", stats.get("total_docs", 0))
    with col3:
        avg_rating = stats.get("avg_rating")
        st.metric(
            "⭐ 用户评分",
            f"{avg_rating:.2f}" if avg_rating else "暂无",
        )
    with col4:
        avg_eval = stats.get("avg_eval_score", 0)
        st.metric("🤖 AI 评估分", f"{avg_eval:.2f}")

    st.markdown("---")

    # 详细统计
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📈 评估分数详情")
        eval_stats = db.get_evaluation_stats()
        if eval_stats and eval_stats.get("total_evaluations", 0) > 0:
            st.metric("综合评分", eval_stats.get("avg_overall", 0))
            st.metric("相关性", eval_stats.get("avg_relevance", 0))
            st.metric("忠实性", eval_stats.get("avg_faithfulness", 0))
            st.metric("完整性", eval_stats.get("avg_completeness", 0))
            st.caption(f"评估次数: {eval_stats.get('total_evaluations', 0)}")
        else:
            st.info("暂无评估数据，开始问答后将自动生成")

    with col2:
        st.subheader("📝 测验统计")
        quiz_stats = db.get_quiz_stats()
        if quiz_stats and quiz_stats.get("total_quiz", 0) > 0:
            st.metric("答题总数", quiz_stats.get("total_quiz", 0))
            st.metric("正确率", f"{quiz_stats.get('accuracy', 0):.1f}%")
            st.metric("答对", quiz_stats.get("correct_count", 0))
            st.metric("答错", quiz_stats.get("wrong_count", 0))
        else:
            st.info("暂无测验数据，前往「自动出题」答题")

    st.markdown("---")

    # 反馈列表
    st.subheader("💬 用户反馈")
    feedbacks = db.get_feedback_list(10)
    if feedbacks:
        for fb in feedbacks:
            stars = "⭐" * fb.get("rating", 0)
            with st.container():
                st.markdown(f"**{stars}** — {fb.get('question', '')[:60]}...")
                st.caption(f"评分: {fb.get('rating', 0)}/5")
                st.markdown("---")
    else:
        st.info("暂无用户反馈")

    # 最近评估列表
    st.subheader("📋 最近评估")
    evaluations = db.get_recent_evaluations(10)
    if evaluations:
        for ev in evaluations:
            with st.container():
                st.markdown(
                    f"**Q:** {ev.get('question', '')[:50]}...  "
                    f"**综合:** {ev.get('overall_score', 0):.1f} | "
                    f"**相关:** {ev.get('relevance_score', 0):.1f} | "
                    f"**忠实:** {ev.get('faithfulness_score', 0):.1f} | "
                    f"**完整:** {ev.get('completeness_score', 0):.1f}"
                )
                st.caption(ev.get("reason", ""))
                st.markdown("---")
    else:
        st.info("暂无评估数据")


# ============================================================
# Tab 4: 资料管理
# ============================================================
with tab4:
    st.header("⚙️ 资料管理")
    st.caption("上传和管理课程资料")

    # 上传文件
    st.subheader("📤 上传课程资料")
    uploaded_file = st.file_uploader(
        "选择文件（支持 .txt / .md 格式）",
        type=["txt", "md"],
        help="上传课程资料文档，系统会自动分块并存入向量库",
    )

    if uploaded_file is not None:
        with st.spinner("正在处理文档..."):
            # 保存上传的文件
            data_dir = BASE_DIR / "data" / "uploads"
            data_dir.mkdir(parents=True, exist_ok=True)
            file_path = data_dir / uploaded_file.name
            file_path.write_bytes(uploaded_file.getbuffer())

            # 加载并分割
            chunks = load_file(file_path)
            stats = get_chunk_stats(chunks)

            # 存入向量库
            st.session_state.vs.add_documents(chunks)

            # 记录到数据库
            st.session_state.db.save_document(
                uploaded_file.name, stats["total_chunks"]
            )

            st.success(
                f"✅ 文件 '{uploaded_file.name}' 处理完成！\n"
                f"   - 分割为 {stats['total_chunks']} 个文本块\n"
                f"   - 共 {stats['total_chars']} 字符\n"
                f"   - 平均每块 {stats['avg_chunk_size']} 字符"
            )

    # 已上传文件列表
    st.markdown("---")
    st.subheader("📋 已上传的资料")

    col1, col2 = st.columns([3, 1])
    with col1:
        docs = st.session_state.db.get_documents()
        if docs:
            for doc in docs:
                st.markdown(
                    f"📄 **{doc['filename']}** "
                    f"— {doc['chunk_count']} 个文本块 "
                    f"— {doc['upload_time']}"
                )
        else:
            st.info("暂无上传记录")
    with col2:
        if st.button("🗑️ 清空所有资料", use_container_width=True):
            st.session_state.vs.delete_all()
            st.success("✅ 向量库已清空")
            st.rerun()

    # 向量库详情
    st.markdown("---")
    st.subheader("🔍 向量库详情")
    col1, col2 = st.columns(2)
    with col1:
        st.metric("文档块总数", st.session_state.vs.count())
    with col2:
        vector_sources = st.session_state.vs.get_sources()
        st.metric("资料来源数", len(vector_sources))
