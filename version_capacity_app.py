from datetime import datetime, timedelta
import streamlit as st
import pandas as pd

# -----------------------------
# 初始化版本信息
# -----------------------------
if 'versions' not in st.session_state:
    st.session_state['versions'] = {
        "0104": {
            "dev_start": datetime(2025,12,3),
            "smoke": datetime(2025,12,17),
            "test_start": datetime(2025,12,18),
            "test_end": datetime(2025,12,31),
            "release": datetime(2026,1,4),
            "dev_capacity": [100,100,100,100,100,100],
            "test_capacity": 200,
            "dev_records": [],
            "test_records": []
        },
        "1217": {
            "dev_start": datetime(2025,11,18),
            "smoke": datetime(2025,12,3),
            "test_start": datetime(2025,12,4),
            "test_end": datetime(2025,12,16),
            "release": datetime(2025,12,17),
            "dev_capacity": [100,100,100,100,100,100],
            "test_capacity": 200,
            "dev_records": [],
            "test_records": []
        },
        "1203": {
            "dev_start": datetime(2025,11,3),
            "smoke": datetime(2025,11,18),
            "test_start": datetime(2025,11,19),
            "test_end": datetime(2025,12,2),
            "release": datetime(2025,12,3),
            "dev_capacity": [100,100,100,100,100,100],
            "test_capacity": 200,
            "dev_records": [],
            "test_records": []
        }
    }

# -----------------------------
# 页面标题
# -----------------------------
st.title("版本人力管理工具（跨版本扣减）")

# -----------------------------
# 需求录入表单
# -----------------------------
st.subheader("录入新需求")
with st.form("req_form"):
    req_id = st.text_input("需求ID")
    req_name = st.text_input("需求名称")
    req_owner = st.text_input("需求提出人")
    
    st.write("开发模块工作量（6个模块）")
    dev_work = [st.number_input(f"模块{i+1}工作量", min_value=0, value=0) for i in range(6)]
    test_work = st.number_input("测试工作量", min_value=0, value=0)
    
    st.write("实际开发/测试时间")
    dev_start = st.date_input("开发开始", datetime.today())
    dev_end = st.date_input("开发结束", datetime.today())
    test_start = st.date_input("测试开始", datetime.today())
    test_end = st.date_input("测试结束", datetime.today())
    
    submitted = st.form_submit_button("提交需求")
    
    if submitted:
        def calculate_overlap(start1, end1, start2, end2):
            """计算两个日期区间的重叠天数"""
            latest_start = max(start1, start2)
            earliest_end = min(end1, end2)
            delta = (earliest_end - latest_start).days + 1
            return max(0, delta)
        
        for v_name, v in st.session_state['versions'].items():
            # ---------------- 开发 ----------------
            overlap_days = calculate_overlap(dev_start, dev_end, v["dev_start"].date(), v["smoke"].date())
            total_dev_days = (dev_end - dev_start).days + 1
            if overlap_days > 0 and total_dev_days > 0:
                ratio = overlap_days / total_dev_days
                work_to_deduct = [round(w*ratio) for w in dev_work]
                v["dev_capacity"] = [c - w for c, w in zip(v["dev_capacity"], work_to_deduct)]
                v["dev_records"].append({
                    "req_id": req_id,
                    "req_name": req_name,
                    "req_owner": req_owner,
                    "deduct_work": work_to_deduct,
                    "ratio": ratio,
                    "overlap_days": overlap_days,
                    "dev_start": dev_start,
                    "dev_end": dev_end
                })
            
            # ---------------- 测试 ----------------
            overlap_days = calculate_overlap(test_start, test_end, v["test_start"].date(), v["test_end"].date())
            total_test_days = (test_end - test_start).days + 1
            if overlap_days > 0 and total_test_days > 0:
                ratio = overlap_days / total_test_days
                work_to_deduct = round(test_work * ratio)
                v["test_capacity"] -= work_to_deduct
                v["test_records"].append({
                    "req_id": req_id,
                    "req_name": req_name,
                    "req_owner": req_owner,
                    "deduct_work": work_to_deduct,
                    "ratio": ratio,
                    "overlap_days": overlap_days,
                    "test_start": test_start,
                    "test_end": test_end
                })
        
        st.success(f"需求 {req_id} 已提交并按比例分配扣减！")

# -----------------------------
# 显示版本人力和扣减明细
# -----------------------------
st.subheader("版本人力状态")
for v_name, v in st.session_state['versions'].items():
    st.write(f"### 版本 {v_name}")
    st.write(f"开发剩余人力: {v['dev_capacity']}")
    st.write(f"测试剩余人力: {v['test_capacity']}")
    
    st.write("开发扣减明细：")
    if v["dev_records"]:
        st.dataframe(pd.DataFrame(v["dev_records"]))
    else:
        st.write("无")
    
    st.write("测试扣减明细：")
    if v["test_records"]:
        st.dataframe(pd.DataFrame(v["test_records"]))
    else:
        st.write("无")
