"""Markdown report viewer and downloader (with PDF support)."""

import streamlit as st

from api_client import get_task_result, list_reports, download_task_report


def render_report_view():
    """Render the report viewer with download support."""
    st.header("查看投研报告")

    # Input: task_id or report_id
    col1, col2 = st.columns([3, 1])
    with col1:
        default_id = st.session_state.get("view_task_id", st.session_state.get("last_task_id", ""))
        task_id = st.text_input(
            "任务 ID",
            value=default_id,
            placeholder="输入任务 ID 查看报告",
        )
    with col2:
        st.write("")
        st.write("")
        if st.button("刷新", use_container_width=True):
            st.rerun()

    if not task_id:
        # Show recent reports
        st.subheader("最近报告")
        try:
            data = list_reports(limit=10)
            reports = data.get("reports", [])
            if not reports:
                st.info("暂无报告")
            else:
                for r in reports:
                    cols = st.columns([2, 2, 1, 1])
                    cols[0].write(f"`{r['report_id']}`")
                    cols[1].write(f"{r['stock_code']}")
                    cols[2].write(f"{r.get('risk_level', 'N/A')}")
                    if cols[3].button("查看", key=f"rep_{r['report_id']}"):
                        st.session_state["view_task_id"] = r["task_id"]
                        st.rerun()
        except Exception as e:
            st.error(f"获取报告列表失败: {e}")
        return

    # Fetch and display
    try:
        result = get_task_result(task_id)
    except Exception as e:
        st.error(f"获取报告失败: {e}")
        return

    status = result.get("status", "unknown")

    if status == "pending":
        st.info("任务尚未开始执行，请稍后再试。")
        return
    elif status == "running":
        st.info("任务正在执行中，请等待完成。")
        return
    elif status == "failed":
        st.error("任务执行失败，无法生成报告。")
        if result.get("error"):
            st.code(result["error"])
        return

    report = result.get("report")
    if not report:
        st.warning("报告内容为空。")
        return

    # Report metadata
    stock_code = result.get("stock_code", "Unknown")
    stock_name = result.get("stock_name", stock_code)
    st.subheader(f"{stock_name} ({stock_code}) 投研报告")
    cols = st.columns([1, 1, 1])
    cols[0].caption(f"任务 ID: `{task_id}`")
    cols[1].caption(f"状态: {status}")
    cols[2].caption(f"Token: {result.get('token_usage', 0)}")

    # Download buttons
    dl_col1, dl_col2 = st.columns(2)
    with dl_col1:
        # Markdown download
        md_filename = f"{stock_code}_report.md"
        st.download_button(
            label="下载 Markdown",
            data=report,
            file_name=md_filename,
            mime="text/markdown",
            use_container_width=True,
        )
    with dl_col2:
        # PDF/HTML download
        if st.button("下载 PDF/网页版", use_container_width=True):
            with st.spinner("正在生成下载文件..."):
                try:
                    file_bytes = download_task_report(task_id)
                    # Determine file type from content header or try to detect
                    # For simplicity, save as .html (weasyprint not available in dev)
                    filename = f"{stock_code}_report.html"
                    st.download_button(
                        label="点击下载",
                        data=file_bytes,
                        file_name=filename,
                        mime="text/html",
                        use_container_width=True,
                        key="pdf_download_btn",
                    )
                except Exception as e:
                    st.error(f"下载失败: {e}")

    # Render markdown
    st.divider()
    st.markdown(report, unsafe_allow_html=True)
