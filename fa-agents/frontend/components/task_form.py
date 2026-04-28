"""Research task submission form with task type selection."""

import re

import streamlit as st

from api_client import create_research_task


TASK_TYPE_OPTIONS = {
    "stock": {"label": "个股投研", "emoji": "📈", "desc": "基本面 + 舆情 + 推演分析"},
    "ipo": {"label": "IPO投研", "emoji": "🆕", "desc": "行业定位 + 募投评估 + 上市前景"},
    "seo": {"label": "定增投研", "emoji": "💰", "desc": "定增目的 + 底价测算 + 摊薄影响"},
}


def render_task_form():
    """Render the task input form with type selection."""
    st.header("发起投研任务")
    st.markdown("选择投研类型并输入标的，AI 将自动完成深度分析。")

    # Task type selection
    task_type_cols = st.columns(3)
    selected_type = st.session_state.get("selected_task_type", "stock")

    for idx, (key, info) in enumerate(TASK_TYPE_OPTIONS.items()):
        with task_type_cols[idx]:
            is_selected = selected_type == key
            btn_type = "primary" if is_selected else "secondary"
            if st.button(
                f"{info['emoji']} {info['label']}",
                key=f"type_{key}",
                use_container_width=True,
                type=btn_type,
            ):
                st.session_state["selected_task_type"] = key
                st.rerun()

    selected_info = TASK_TYPE_OPTIONS[selected_type]
    st.caption(f"当前类型: **{selected_info['label']}** — {selected_info['desc']}")
    st.divider()

    # Input form
    with st.form("research_form"):
        col1, col2 = st.columns([2, 1])
        with col1:
            placeholder = "例如: 000001.SZ 或 600519.SH"
            if selected_type == "ipo":
                placeholder = "例如: 688981 或 拟IPO企业名称"
            stock_code = st.text_input(
                "标的代码/名称",
                placeholder=placeholder,
                help="支持 A 股代码或企业名称",
            )
        with col2:
            stock_name = st.text_input(
                "显示名称 (可选)",
                placeholder="例如: 平安银行",
            )

        submitted = st.form_submit_button(
            f"开始{selected_info['label']}",
            use_container_width=True,
            type="primary",
        )

    if submitted:
        if not stock_code or not stock_code.strip():
            st.error("请输入标的代码或名称")
            return

        code = stock_code.strip()
        name = stock_name.strip() or None

        # Basic validation for stock codes
        if selected_type == "stock":
            code_upper = code.upper()
            if not re.match(r"^\d{6}\.(SZ|SH|BJ)$", code_upper):
                st.warning("股票代码格式建议为: 000001.SZ 或 600519.SH")

        with st.spinner(f"正在创建{selected_info['label']}任务..."):
            try:
                result = create_research_task(code, name, task_type=selected_type)
                task_id = result["task_id"]
                status = result["status"]

                st.success(f"任务已创建！任务 ID: `{task_id}`")
                st.info(f"当前状态: **{status}**")

                st.session_state["last_task_id"] = task_id

                col1, col2 = st.columns(2)
                with col1:
                    if st.button("查看任务状态", key="goto_status"):
                        st.session_state["nav_page"] = "任务状态"
                        st.rerun()
                with col2:
                    st.code(task_id, language="text")

            except Exception as e:
                st.error(f"创建任务失败: {e}")

    # Quick examples
    with st.expander("快速示例"):
        if selected_type == "stock":
            st.markdown("""
            | 股票代码 | 名称 |
            |----------|------|
            | 000001.SZ | 平安银行 |
            | 600519.SH | 贵州茅台 |
            | 300750.SZ | 宁德时代 |
            | 002594.SZ | 比亚迪 |
            """)
            if st.button("使用 000001.SZ (平安银行)", key="ex_stock"):
                st.session_state["example_code"] = "000001.SZ"
                st.session_state["example_name"] = "平安银行"
                st.rerun()
        elif selected_type == "ipo":
            st.markdown("""
            | 企业代码 | 名称 |
            |----------|------|
            | 688981 | 中芯国际 |
            | 300308 | 中际旭创 |
            """)
            if st.button("使用 688981 (中芯国际)", key="ex_ipo"):
                st.session_state["example_code"] = "688981"
                st.session_state["example_name"] = "中芯国际"
                st.rerun()
        else:  # seo
            st.markdown("""
            | 股票代码 | 名称 |
            |----------|------|
            | 300308 | 中际旭创 |
            | 000001.SZ | 平安银行 |
            """)
            if st.button("使用 300308 (中际旭创)", key="ex_seo"):
                st.session_state["example_code"] = "300308"
                st.session_state["example_name"] = "中际旭创"
                st.rerun()
