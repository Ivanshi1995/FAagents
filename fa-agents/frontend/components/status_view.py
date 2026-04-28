"""Real-time task status polling view."""

import time

import streamlit as st

from api_client import get_task_status, list_tasks


def _status_badge(status: str) -> str:
    badges = {
        "pending": "🟡 等待中",
        "running": "🔵 执行中",
        "completed": "🟢 已完成",
        "failed": "🔴 失败",
    }
    return badges.get(status, f"⚪ {status}")


def _task_type_label(task_type: str) -> str:
    labels = {
        "stock_research": "📈 个股",
        "ipo_research": "🆕 IPO",
        "seo_research": "💰 定增",
    }
    return labels.get(task_type, task_type)


def render_status_view():
    """Render the task status view with polling."""
    st.header("任务状态")

    # Task ID input
    col1, col2 = st.columns([3, 1])
    with col1:
        default_id = st.session_state.get("last_task_id", "")
        task_id = st.text_input(
            "任务 ID",
            value=default_id,
            placeholder="输入任务 ID 查询状态",
        )
    with col2:
        st.write("")
        st.write("")
        refresh = st.button("刷新", use_container_width=True)

    if not task_id:
        # Show recent tasks
        st.subheader("最近任务")
        try:
            data = list_tasks(limit=10)
            tasks = data.get("tasks", [])
            if not tasks:
                st.info("暂无任务")
            else:
                for t in tasks:
                    cols = st.columns([2, 2, 1, 1, 1, 1])
                    cols[0].write(f"`{t['task_id']}`")
                    cols[1].write(f"{t['stock_code']} ({t.get('stock_name', '')})")
                    cols[2].write(_task_type_label(t.get("task_type", "stock_research")))
                    cols[3].write(_status_badge(t["status"]))
                    cols[4].write(f"{t.get('token_usage', 0)} tokens")
                    if cols[5].button("查看", key=f"btn_{t['task_id']}"):
                        st.session_state["last_task_id"] = t["task_id"]
                        st.rerun()
        except Exception as e:
            st.error(f"获取任务列表失败: {e}")
        return

    # Poll status
    status_placeholder = st.empty()

    # Fetch once immediately (or on refresh)
    try:
        data = get_task_status(task_id)
    except Exception as e:
        status_placeholder.error(f"查询失败: {e}")
        return

    status = data.get("status", "unknown")

    with status_placeholder.container():
        st.subheader(f"任务: `{task_id}`")

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("状态", _status_badge(status))
        col2.metric("类型", _task_type_label(data.get("task_type", "stock_research")))
        col3.metric("标的", data.get("stock_code", "N/A"))
        col4.metric("Token 消耗", data.get("token_usage", 0))

        if data.get("duration_seconds"):
            st.caption(f"耗时: {data['duration_seconds']:.1f} 秒")

        if data.get("error"):
            st.error(f"错误: {data['error']}")

        # Progress bar for running tasks
        if status == "running":
            st.progress(50, text="正在分析中...")
            st.info("任务正在后台执行，每 5 秒自动刷新。")

        # Auto-refresh for pending/running
        if status in ("pending", "running"):
            time.sleep(5)
            st.rerun()

        # Actions for completed tasks
        if status == "completed":
            st.success("分析完成！")
            col1, col2 = st.columns(2)
            with col1:
                if st.button("查看报告", use_container_width=True):
                    st.session_state["view_task_id"] = task_id
                    st.session_state["nav_page"] = "查看报告"
                    st.rerun()
            with col2:
                st.code(task_id, language="text")

        if status == "failed":
            st.error("任务执行失败，请检查后端日志。")
