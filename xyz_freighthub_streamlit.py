# ==============================================================================
# HỌC PHẦN: TRÍ TUỆ NHÂN TẠO VÀ ỨNG DỤNG - BÀI LAB 2
# ĐỀ TÀI: HỆ THỐNG AI AGENT PRICING, BOOKING, QUẢN TRỊ VÒNG ĐỜI & BÁO CÁO TÀI CHÍNH
# ĐƠN VỊ ÁP DỤNG: CÔNG TY CỔ PHẦN THỰC PHẨM VÀ NƯỚC GIẢI KHÁT XYZ
# VAI TRÒ VẬN HÀNH: PRICING SPECIALIST & BOOKING MANAGER (ADMIN • BP. XNK)
# GIAO DIỆN ĐẦY ĐỦ 8 PHÂN HỆ + 5 BIỂU ĐỒ MATPLOTLIB + HEATMAP + CSV / PDF / DRIVE
# ==============================================================================

import os
from io import BytesIO
from datetime import datetime
from typing import Tuple, List

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
from matplotlib.backends.backend_pdf import PdfPages

# ------------------------------------------------------------------------------
# 1. CẤU HÌNH TRANG WEB & QUY TẮC BẢNG MÀU ĐỒNG NHẤT CHO BIỂU ĐỒ
# ------------------------------------------------------------------------------
st.set_page_config(
    page_title="XYZ FreightHub | AI Agent & Financial Portal",
    page_icon="🚢",
    layout="wide",
    initial_sidebar_state="expanded"
)

PALETTE = {
    "navy": "#162D50",     # Màu chủ đạo: Doanh thu / O/F / Lợi nhuận thực tế
    "blue": "#2563EB",     # Màu bổ trợ 1: Container 20'DC / Tăng trưởng
    "teal": "#0D9488",     # Màu bổ trợ 2: Lợi nhuận dự báo / Xu hướng / DDP
    "amber": "#D97706",    # Màu cảnh báo nhẹ: Local Charges / Mùa cao điểm
    "rose": "#E11D48",     # Màu cảnh báo đỏ: Vượt ngưỡng ngân sách dự kiến
    "slate": "#64748B",    # Màu trung tính: LCL / Air
}

plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial", "sans-serif"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["axes.edgecolor"] = "#CBD5E1"
plt.rcParams["axes.linewidth"] = 0.8
try:
    # Tắt phân tích cú pháp LaTeX cho ký tự '$' để tránh lỗi MathTextParser
    plt.rcParams["text.parse_math"] = False
except KeyError:
    pass


# ------------------------------------------------------------------------------
# 2. KHỞI TẠO DỮ LIỆU ĐỘNG TRONG SESSION STATE (ĐỦ 8 PHÂN HỆ)
# ------------------------------------------------------------------------------
def init_session_state():
    """Khởi tạo toàn bộ dữ liệu nghiệp vụ và tài chính cho 8 phân hệ."""
    if "ports_df" not in st.session_state:
        st.session_state.ports_df = pd.DataFrame([
            {"UN/LOCODE": "VNSGN", "IATA": "SGN", "Tên Cảng": "Cảng Cát Lái (TP. Hồ Chí Minh)", "Quốc Gia": "Việt Nam", "Khu Vực": "Vietnam", "EU_Parity": False},
            {"UN/LOCODE": "VNVUT", "IATA": "SGN", "Tên Cảng": "Cảng Cái Mép – Thị Vải", "Quốc Gia": "Việt Nam", "Khu Vực": "Vietnam", "EU_Parity": False},
            {"UN/LOCODE": "VNHPH", "IATA": "HPH", "Tên Cảng": "Cảng Hải Phòng / Lạch Huyện", "Quốc Gia": "Việt Nam", "Khu Vực": "Vietnam", "EU_Parity": False},
            {"UN/LOCODE": "DEHAM", "IATA": "HAM", "Tên Cảng": "Hamburg", "Quốc Gia": "Đức (Germany)", "Khu Vực": "Europe", "EU_Parity": True},
            {"UN/LOCODE": "NLRTM", "IATA": "RTM", "Tên Cảng": "Rotterdam", "Quốc Gia": "Hà Lan (Netherlands)", "Khu Vực": "Europe", "EU_Parity": True},
            {"UN/LOCODE": "BEANR", "IATA": "ANR", "Tên Cảng": "Antwerp", "Quốc Gia": "Bỉ (Belgium)", "Khu Vực": "Europe", "EU_Parity": True},
            {"UN/LOCODE": "DEBRV", "IATA": "BRV", "Tên Cảng": "Bremerhaven", "Quốc Gia": "Đức (Germany)", "Khu Vực": "Europe", "EU_Parity": True},
            {"UN/LOCODE": "UZTAS", "IATA": "TAS", "Tên Cảng": "Tashkent (Ga Chukursay Sea-Rail)", "Quốc Gia": "Uzbekistan", "Khu Vực": "Central Asia", "EU_Parity": False},
            {"UN/LOCODE": "USCHI", "IATA": "ORD", "Tên Cảng": "Chicago (IPI Rail Ramp)", "Quốc Gia": "Hoa Kỳ (USA)", "Khu Vực": "North America", "EU_Parity": False},
            {"UN/LOCODE": "SGSIN", "IATA": "SIN", "Tên Cảng": "Singapore (PSA / Changi)", "Quốc Gia": "Singapore", "Khu Vực": "Asia", "EU_Parity": False},
            {"UN/LOCODE": "KRPUS", "IATA": "PUS", "Tên Cảng": "Busan", "Quốc Gia": "Hàn Quốc (South Korea)", "Khu Vực": "Asia", "EU_Parity": False},
            {"UN/LOCODE": "AEJEA", "IATA": "DXB", "Tên Cảng": "Jebel Ali (Dubai)", "Quốc Gia": "UAE", "Khu Vực": "Middle East", "EU_Parity": False},
            {"UN/LOCODE": "BRSSZ", "IATA": "SAO", "Tên Cảng": "Santos", "Quốc Gia": "Brazil", "Khu Vực": "South America", "EU_Parity": False},
        ])

    if "partners_df" not in st.session_state:
        st.session_state.partners_df = pd.DataFrame([
            {"Mã": "HLCU", "Tên Đối Tác": "Hapag-Lloyd", "Loại Hình": "Carrier", "Thế Mạnh": "Đức & EU Base Ports (Direct)"},
            {"Mã": "MSCU", "Tên Đối Tác": "MSC (Mediterranean Shipping Co.)", "Loại Hình": "Carrier", "Thế Mạnh": "Châu Âu, Mỹ, Trung Đông"},
            {"Mã": "EGLV", "Tên Đối Tác": "Evergreen Line", "Loại Hình": "Carrier", "Thế Mạnh": "Châu Âu, Mỹ, Đài Loan, Nội Á"},
            {"Mã": "ONEY", "Tên Đối Tác": "ONE (Ocean Network Express)", "Loại Hình": "Carrier", "Thế Mạnh": "Nhật Bản, Hàn Quốc, Mỹ, EU"},
            {"Mã": "SINO", "Tên Đối Tác": "Sinotrans / RZD Logistics", "Loại Hình": "NVOCC", "Thế Mạnh": "Sea-Rail đi Uzbekistan & Trung Á"},
            {"Mã": "KHNN", "Tên Đối Tác": "Kuehne+Nagel (KN)", "Loại Hình": "Forwarder", "Thế Mạnh": "DDP giao tận kho EU & Bắc Mỹ"},
            {"Mã": "DGFV", "Tên Đối Tác": "DHL Global Forwarding", "Loại Hình": "Forwarder", "Thế Mạnh": "Air Freight hàng mẫu & LCL"},
            {"Mã": "PLBR", "Tên Đối Tác": "Pacific Logistics & Customs Broker", "Loại Hình": "Broker", "Thế Mạnh": "Môi giới cước & Khai báo hải quan DDP"},
        ])

    if "inquiries" not in st.session_state:
        st.session_state.inquiries = [
            {
                "id": "INQ-2026-101",
                "time": "08:30 Hôm nay",
                "role": "Export Sales",
                "sender": "Anh Minh (Export Sales)",
                "prompt": "Cho em cước đến Uzbekistan, Hamburg tuần này nhé, báo giúp em đủ FOB, CIF/CFR và giao tận kho DDP luôn ạ.",
                "pol": "VNSGN",
                "pods": ["DEHAM", "UZTAS"],
                "mode": "FCL_DRY",
                "term": "DDP",
                "status": "RECHECKING"
            },
            {
                "id": "INQ-2026-102",
                "time": "09:10 Hôm nay",
                "role": "Kế toán trưởng",
                "sender": "Chị Lan (Kế toán trưởng)",
                "prompt": "Kiểm tra giúp chị giá cước DDP đi Chicago (Mỹ) 01 cont 40'HC để đối chiếu hạn mức L/C và chi phí thuế nhập khẩu nhé.",
                "pol": "VNSGN",
                "pods": ["USCHI"],
                "mode": "MULTIMODAL",
                "term": "DDP",
                "status": "PENDING"
            },
            {
                "id": "INQ-2026-103",
                "time": "09:45 Hôm nay",
                "role": "Ban lãnh đạo",
                "sender": "Anh Hùng (Phó Tổng Giám đốc)",
                "prompt": "Báo gấp cho anh phương án cước tàu nhanh nhất đi Jebel Ali (Dubai) và Santos (Brazil) cho kế hoạch mở rộng quý tới.",
                "pol": "VNSGN",
                "pods": ["AEJEA", "BRSSZ"],
                "mode": "FCL_DRY",
                "term": "CIF",
                "status": "PENDING"
            },
            {
                "id": "INQ-2026-104",
                "time": "10:05 Hôm nay",
                "role": "Assistant Sales",
                "sender": "Bạn Thảo (Assistant Sales)",
                "prompt": "Chị ơi báo giúp em giá đi Air hoặc hàng lẻ LCL đi Singapore tuần này cho 2 kiện hàng mẫu (185kg, 120x80x110cm, có pallet) ạ.",
                "pol": "VNSGN",
                "pods": ["SGSIN"],
                "mode": "LCL_AIR",
                "term": "CIF",
                "status": "QUOTED"
            }
        ]

    if "active_inq_id" not in st.session_state:
        st.session_state.active_inq_id = "INQ-2026-101"

    if "quotes" not in st.session_state:
        st.session_state.quotes = [
            {
                "ID": "RQ-01",
                "Đối Tác": "HAPAG-LLOYD (HLCU)",
                "Nhóm": "Carrier",
                "Tuyến": "VNSGN → DEHAM (Hamburg & EU Base Ports: RTM/ANR/BRV)",
                "O/F 20'DC": 1850,
                "O/F 40'HC": 3100,
                "Buying 40'HC": 2920,
                "Transit": "29 ngày (Direct)",
                "Local POL": "THC $135/$205 • BILL $45 • SEAL $10 • ENS $35",
                "LCC POD": "D/O 85€ • THC 245€ • ISPS 18€",
                "Freetime": "7d POL / 14d Combined POD",
                "Valid Date": "2026-12-20",
                "DDP Dest": "Trucking kho 22113 Hamburg: 420€/480€ • HQ Đức: 165€",
                "Trạng Thái": "VERIFIED",
                "Lỗi Thiếu": ""
            },
            {
                "ID": "RQ-02",
                "Đối Tác": "EVERGREEN LINE (EGLV)",
                "Nhóm": "Carrier",
                "Tuyến": "VNSGN → DEHAM (Hamburg & EU Base Ports)",
                "O/F 20'DC": 1800,
                "O/F 40'HC": 3050,
                "Buying 40'HC": 2880,
                "Transit": "31 ngày (Direct)",
                "Local POL": "THC $135/$205 • BILL $42 (Thiếu phí ENS)",
                "LCC POD": "",
                "Freetime": "7d POL / Chưa rõ Freetime POD",
                "Valid Date": "",
                "DDP Dest": "",
                "Trạng Thái": "NEEDS_RECHECK",
                "Lỗi Thiếu": "Thiếu LCC at POD tại Hamburg; Thiếu phí ENS & Valid Date; Chưa xác nhận Freetime POD"
            },
            {
                "ID": "RQ-03",
                "Đối Tác": "SINOTRANS / RZD LOGISTICS",
                "Nhóm": "NVOCC",
                "Tuyến": "VNSGN → UZTAS (Tashkent, Uzbekistan • Sea-Rail)",
                "O/F 20'DC": 3650,
                "O/F 40'HC": 5400,
                "Buying 40'HC": 5050,
                "Transit": "35 ngày (Sea + Rail xuyên Á)",
                "Local POL": "THC $135/$205 • BILL $45 • SOC Fee $250/$400",
                "LCC POD": "Nâng hạ ga Tashkent: $140/cont",
                "Freetime": "7d POL / 5d miễn lưu toa SOC POD",
                "Valid Date": "2026-12-22",
                "DDP Dest": "Trucking Ga Tashkent → Kho khách: $280/$350 • HQ Uzbekistan: $220 • C/O, COA & SMGS",
                "Trạng Thái": "VERIFIED",
                "Lỗi Thiếu": ""
            },
            {
                "ID": "RQ-04",
                "Đối Tác": "PACIFIC LOGISTICS & CUSTOMS BROKER",
                "Nhóm": "Broker",
                "Tuyến": "VNSGN → USCHI (Chicago IPI Rail Ramp • DDP Door)",
                "O/F 20'DC": 3250,
                "O/F 40'HC": 4850,
                "Buying 40'HC": 4520,
                "Transit": "25 ngày (18d Sea + 7d Rail IPI)",
                "Local POL": "THC $135/$205 • BILL $45 • AMS $35 • ISF $45",
                "LCC POD": "Chassis Mỹ $45/ngày • Clean Truck $20/TEU",
                "Freetime": "7d POL / 14d Combined DEM/DET",
                "Valid Date": "2026-12-24",
                "DDP Dest": "Trucking IPI Chicago Door: $550/$680 • CBP $250 • FDA Prior Notice",
                "Trạng Thái": "VERIFIED",
                "Lỗi Thiếu": ""
            }
        ]

    if "market_rates_df" not in st.session_state:
        st.session_state.market_rates_df = pd.DataFrame([
            {
                "Tuyến Cảng & Nhóm Đồng Giá": "VNSGN → DEHAM (Hamburg & EU Base Ports: RTM/ANR/BRV)",
                "Đối Tác / Hãng Tàu": "HAPAG-LLOYD (Carrier)",
                "Kỳ Trước 40'HC ($)": 3250,
                "Giá Mới 20'DC ($)": 1850,
                "Giá Mới 40'HC ($)": 3100,
                "TB Thị Trường 40'HC ($)": 3210,
                "Biến Động": "↓ Giảm $150 (-4.6%)",
                "Hiệu Lực & Ghi Chú": "Valid 20/12/2026 • Đã gồm LSS • 14d POD"
            },
            {
                "Tuyến Cảng & Nhóm Đồng Giá": "VNSGN → UZTAS (Tashkent, Uzbekistan • Sea-Rail)",
                "Đối Tác / Hãng Tàu": "SINOTRANS / RZD (NVOCC)",
                "Kỳ Trước 40'HC ($)": 5250,
                "Giá Mới 20'DC ($)": 3650,
                "Giá Mới 40'HC ($)": 5400,
                "TB Thị Trường 40'HC ($)": 5550,
                "Biến Động": "↑ Tăng +$150 (+2.9%)",
                "Hiệu Lực & Ghi Chú": "Valid 22/12/2026 • SOC Cont • T/T 35d"
            },
            {
                "Tuyến Cảng & Nhóm Đồng Giá": "VNSGN → USCHI (Chicago IPI Rail Ramp • DDP)",
                "Đối Tác / Hãng Tàu": "KUEHNE+NAGEL & ONE (FWD/Carrier)",
                "Kỳ Trước 40'HC ($)": 5100,
                "Giá Mới 20'DC ($)": 3250,
                "Giá Mới 40'HC ($)": 4850,
                "TB Thị Trường 40'HC ($)": 4980,
                "Biến Động": "↓ Giảm $250 (-4.9%)",
                "Hiệu Lực & Ghi Chú": "Valid 24/12/2026 • Gồm Rail IPI & ISF"
            }
        ])

    if "compliance_depts" not in st.session_state:
        st.session_state.compliance_depts = {
            "Sales & Tài chính – Kế toán (Hợp đồng & L/C)": True,
            "Bộ phận QA/QC (Tiêu chuẩn chất lượng & COA)": True,
            "Bộ phận Marketing (Nhãn mác & Bao bì xuất khẩu)": True,
            "Kho & Vận hành sản xuất (Tiến độ đóng hàng)": False,
            "BP. XNK (Hồ sơ C/O, Health Certificate & Kiểm dịch)": False
        }

    if "shipment_stage" not in st.session_state:
        st.session_state.shipment_stage = 3

    if "exceptions_list" not in st.session_state:
        st.session_state.exceptions_list = [
            {
                "id": "EXC-01",
                "type": "REVISED",
                "bkNo": "HLCUSGN261209452",
                "route": "Hapag-Lloyd • VNSGN → DEHAM (DDP)",
                "before": "Tàu AL NEFUD • ETD 18/12 • SI Cut-off 15/12",
                "after": "Tàu AL QADISIYA • ETD 21/12 (+3d) • SI Cut-off 18/12",
                "note": "Dời lịch 3 ngày, vẫn đạt Latest Shipment Date L/C (22/12). Cập nhật ngày tàu trên C/O & Health.",
                "resolved": False
            },
            {
                "id": "EXC-02",
                "type": "HOLD",
                "bkNo": "SINO261209811",
                "route": "Sinotrans • VNSGN → UZTAS (CFR)",
                "before": "Kéo vỏ cont SOC ngày 14/12",
                "after": "HOLD cấp vỏ SOC 48h để kiểm tra kỹ thuật đường sắt",
                "note": "Đã tự động tạm khóa lệnh điều xe kéo rỗng & Eport.",
                "resolved": False
            },
            {
                "id": "EXC-03",
                "type": "REROUTE",
                "bkNo": "MSCDEHAM26120714",
                "route": "MSC • VNSGN → DEHAM (CIF)",
                "before": "Qua kênh Suez • T/T 28 ngày",
                "after": "Vòng Mũi Hảo Vọng • T/T 36 ngày (+8d) • Phụ phí +$300",
                "note": "Cảnh báo QA/QC kiểm tra Shelf-life & trình Ban lãnh đạo duyệt phụ phí +$300/cont.",
                "resolved": False
            },
            {
                "id": "EXC-04",
                "type": "CANCELLED",
                "bkNo": "EGLVUSLAX26120590",
                "route": "Evergreen • VNSGN → USLAX (CIF)",
                "before": "Tàu EVER SMILE • ETD 16/12",
                "after": "CANCELLED (Cắt chuyến Blank Sailing • $0 phí phạt)",
                "note": "Lập phiếu hoàn phí Eport & chuyển tuyến sang Tab 1 để Re-booking.",
                "resolved": False
            }
        ]

    if "df_finance" not in st.session_state:
        st.session_state.df_finance = pd.DataFrame([
            {"Thang": "T1/2026",  "Cao_Diem": False, "Loai_Cont": "40'HC", "Doanh_Thu": 285000, "Cuoc_OF": 172000, "Local_Charges": 42000, "Phi_DDP": 22000, "Ngan_Sach": 245000, "LN_Du_Bao": 46000},
            {"Thang": "T2/2026",  "Cao_Diem": False, "Loai_Cont": "20'DC", "Doanh_Thu": 260000, "Cuoc_OF": 158000, "Local_Charges": 39000, "Phi_DDP": 20000, "Ngan_Sach": 225000, "LN_Du_Bao": 41000},
            {"Thang": "T3/2026",  "Cao_Diem": False, "Loai_Cont": "40'HC", "Doanh_Thu": 310000, "Cuoc_OF": 186000, "Local_Charges": 46000, "Phi_DDP": 24000, "Ngan_Sach": 262000, "LN_Du_Bao": 52000},
            {"Thang": "T4/2026",  "Cao_Diem": False, "Loai_Cont": "40'HC", "Doanh_Thu": 325000, "Cuoc_OF": 194000, "Local_Charges": 48500, "Phi_DDP": 25500, "Ngan_Sach": 272000, "LN_Du_Bao": 55000},
            {"Thang": "T5/2026",  "Cao_Diem": False, "Loai_Cont": "40'RH", "Doanh_Thu": 340000, "Cuoc_OF": 202000, "Local_Charges": 52000, "Phi_DDP": 27000, "Ngan_Sach": 285000, "LN_Du_Bao": 58000},
            {"Thang": "T6/2026",  "Cao_Diem": False, "Loai_Cont": "40'HC", "Doanh_Thu": 355000, "Cuoc_OF": 211000, "Local_Charges": 54000, "Phi_DDP": 28000, "Ngan_Sach": 295000, "LN_Du_Bao": 61000},
            {"Thang": "T7/2026",  "Cao_Diem": False, "Loai_Cont": "20'DC", "Doanh_Thu": 370000, "Cuoc_OF": 220000, "Local_Charges": 56500, "Phi_DDP": 29500, "Ngan_Sach": 308000, "LN_Du_Bao": 63000},
            {"Thang": "T8/2026",  "Cao_Diem": True,  "Loai_Cont": "40'HC", "Doanh_Thu": 410000, "Cuoc_OF": 252000, "Local_Charges": 66000, "Phi_DDP": 34000, "Ngan_Sach": 340000, "LN_Du_Bao": 68000},
            {"Thang": "T9/2026",  "Cao_Diem": True,  "Loai_Cont": "40'HC", "Doanh_Thu": 435000, "Cuoc_OF": 268000, "Local_Charges": 71500, "Phi_DDP": 36500, "Ngan_Sach": 360000, "LN_Du_Bao": 72000},
            {"Thang": "T10/2026", "Cao_Diem": True,  "Loai_Cont": "40'RH", "Doanh_Thu": 455000, "Cuoc_OF": 279000, "Local_Charges": 75000, "Phi_DDP": 38000, "Ngan_Sach": 378000, "LN_Du_Bao": 75000},
            {"Thang": "T11/2026", "Cao_Diem": True,  "Loai_Cont": "40'HC", "Doanh_Thu": 480000, "Cuoc_OF": 295000, "Local_Charges": 81000, "Phi_DDP": 41000, "Ngan_Sach": 398000, "LN_Du_Bao": 78000},
            {"Thang": "T12/2026", "Cao_Diem": True,  "Loai_Cont": "40'HC", "Doanh_Thu": 495000, "Cuoc_OF": 304000, "Local_Charges": 84500, "Phi_DDP": 42500, "Ngan_Sach": 412000, "LN_Du_Bao": 81000},
        ])


# ------------------------------------------------------------------------------
# 3. CÁC HÀM NGHIỆP VỤ & TÀI CHÍNH (AI RE-CHECK, 5 BIỂU ĐỒ MATPLOTLIB, PDF)
# ------------------------------------------------------------------------------
def audit_quotation_rules(quote_dict: dict, incoterm: str) -> Tuple[bool, List[str]]:
    """Kiểm tra chéo tự động (AI Re-check) báo giá đối tác."""
    errors = []
    if not str(quote_dict.get("LCC POD", "")).strip():
        errors.append("Thiếu biểu phí địa phương tại cảng đến (LCC at POD)")
    if not str(quote_dict.get("Valid Date", "")).strip():
        errors.append("Thiếu ngày hết hạn báo giá (Valid Date)")
    if "chưa rõ" in str(quote_dict.get("Freetime", "")).lower():
        errors.append("Chưa xác nhận số ngày Freetime DEM/DET tại cảng đến")
    if incoterm == "DDP" and not str(quote_dict.get("DDP Dest", "")).strip():
        errors.append("Lô hàng DDP nhưng thiếu chi phí Trucking at DEST & quy định nhập khẩu")
    return (len(errors) == 0, errors)


def compute_finance_dataframe(df_raw: pd.DataFrame) -> pd.DataFrame:
    """Tính toán toàn bộ chỉ số tài chính & cảnh báo vượt ngưỡng ngân sách."""
    df = df_raw.copy()
    df["Tong_CP_Thuc_Te"] = df["Cuoc_OF"] + df["Local_Charges"] + df["Phi_DDP"]
    df["LN_Thuc_Te"] = df["Doanh_Thu"] - df["Tong_CP_Thuc_Te"]
    df["Bien_LN_Pct"] = ((df["LN_Thuc_Te"] / df["Doanh_Thu"]) * 100).round(2)
    df["ROI_Logistics_Pct"] = ((df["LN_Thuc_Te"] / df["Tong_CP_Thuc_Te"]) * 100).round(2)
    df["Ty_Trong_LCC_Pct"] = ((df["Local_Charges"] / df["Tong_CP_Thuc_Te"]) * 100).round(2)
    df["Chenh_Lech_Ngan_Sach"] = df["Tong_CP_Thuc_Te"] - df["Ngan_Sach"]
    df["Canh_Bao"] = np.where(
        df["Chenh_Lech_Ngan_Sach"] > 0,
        "🚨 Vượt +$" + df["Chenh_Lech_Ngan_Sach"].astype(int).astype(str),
        "✓ Đạt chuẩn"
    )
    return df


def build_five_finance_charts(df_fin: pd.DataFrame) -> dict:
    """Tạo 5 biểu đồ Matplotlib đồng nhất bảng màu chuẩn (gồm cả Heatmap)."""
    figs = {}

    # 1. Biểu đồ đường: Xu hướng lợi nhuận qua các tháng
    fig1, ax1 = plt.subplots(figsize=(7.5, 3.6))
    ax1.plot(df_fin["Thang"], df_fin["LN_Thuc_Te"], marker="o", linewidth=2.6, color=PALETTE["teal"], markerfacecolor=PALETTE["navy"], label="Lợi nhuận thực tế (USD)")
    ax1.fill_between(df_fin["Thang"], df_fin["LN_Thuc_Te"], color=PALETTE["teal"], alpha=0.14)
    ax1.axvspan(7, 11, color=PALETTE["amber"], alpha=0.10, label="Cao điểm (T8–T12)")
    ax1.set_title("Biểu Đồ 1: Xu Hướng Lợi Nhuận Thực Tế Qua Các Tháng (USD)", fontsize=10.5, fontweight="bold", color=PALETTE["navy"])
    ax1.yaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))
    ax1.tick_params(axis="x", rotation=35, labelsize=8.5)
    ax1.grid(axis="y", linestyle="--", alpha=0.45)
    ax1.legend(fontsize=8.5)
    fig1.tight_layout()
    figs["fig1"] = fig1

    # 2. Biểu đồ cột: So sánh doanh thu theo từng loại container
    cont_rev = {
        "40'HC": 2260000,
        "20'DC": 1240000,
        "40'RH": 615000,
        "20'RF": 245000,
        "LCL/Air": 160000
    }
    fig2, ax2 = plt.subplots(figsize=(7.5, 3.6))
    bars = ax2.bar(list(cont_rev.keys()), list(cont_rev.values()), color=[PALETTE["navy"], PALETTE["blue"], PALETTE["teal"], PALETTE["amber"], PALETTE["slate"]], width=0.52)
    ax2.set_title("Biểu Đồ 2: So Sánh Doanh Thu Theo Từng Loại Container (USD)", fontsize=10.5, fontweight="bold", color=PALETTE["navy"])
    ax2.yaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))
    ax2.grid(axis="y", linestyle="--", alpha=0.45)
    for b in bars:
        h = b.get_height()
        ax2.annotate(f"${h:,.0f}", xy=(b.get_x() + b.get_width() / 2, h), xytext=(0, 3), textcoords="offset points", ha="center", fontsize=8, fontweight="bold")
    fig2.tight_layout()
    figs["fig2"] = fig2

    # 3. Biểu đồ cột nhóm: Lợi nhuận Thực tế vs. Dự báo
    x = np.arange(len(df_fin["Thang"]))
    w = 0.38
    fig3, ax3 = plt.subplots(figsize=(7.5, 3.6))
    ax3.bar(x - w / 2, df_fin["LN_Thuc_Te"], width=w, color=PALETTE["navy"], label="LN Thực tế (Actual)")
    ax3.bar(x + w / 2, df_fin["LN_Du_Bao"], width=w, color=PALETTE["teal"], label="LN Dự báo (Forecast)")
    ax3.set_title("Biểu Đồ 3: So Sánh Lợi Nhuận Thực Tế vs. Dự Báo Theo Tháng", fontsize=10.5, fontweight="bold", color=PALETTE["navy"])
    ax3.set_xticks(x)
    ax3.set_xticklabels(df_fin["Thang"], rotation=35, fontsize=8.5)
    ax3.yaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))
    ax3.grid(axis="y", linestyle="--", alpha=0.45)
    ax3.legend(fontsize=8.5)
    fig3.tight_layout()
    figs["fig3"] = fig3

    # 4. Biểu đồ cột chồng: O/F, Local Charges & DDP so với Ngân sách
    fig4, ax4 = plt.subplots(figsize=(7.5, 3.6))
    ax4.bar(df_fin["Thang"], df_fin["Cuoc_OF"], color=PALETTE["navy"], label="Cước O/F")
    ax4.bar(df_fin["Thang"], df_fin["Local_Charges"], bottom=df_fin["Cuoc_OF"], color=PALETTE["amber"], label="Local Charges")
    ax4.bar(df_fin["Thang"], df_fin["Phi_DDP"], bottom=df_fin["Cuoc_OF"] + df_fin["Local_Charges"], color=PALETTE["teal"], label="Phí DDP/Khác")
    ax4.plot(df_fin["Thang"], df_fin["Ngan_Sach"], color=PALETTE["rose"], linestyle="--", marker="D", linewidth=2, label="Ngân sách dự kiến")
    ax4.set_title("Biểu Đồ 4: Cột Chồng Chi Phí O/F, Local Charges & Ngân Sách", fontsize=10.5, fontweight="bold", color=PALETTE["navy"])
    ax4.yaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))
    ax4.tick_params(axis="x", rotation=35, labelsize=8.5)
    ax4.grid(axis="y", linestyle="--", alpha=0.45)
    ax4.legend(fontsize=8)
    fig4.tight_layout()
    figs["fig4"] = fig4

    # 5. Biểu đồ Heatmap: Biến động chi phí theo Tháng & Loại container
    cont_labels = ["20'DC", "40'HC", "20'RF", "40'RH", "LCL/Air"]
    months_short = ["T1", "T2", "T3", "T4", "T5", "T6", "T7", "T8", "T9", "T10", "T11", "T12"]
    heat_matrix = np.array([
        [1820, 1790, 1850, 1880, 1910, 1950, 1990, 2180, 2260, 2320, 2410, 2460],
        [3050, 2990, 3120, 3180, 3240, 3310, 3390, 3720, 3860, 3980, 4120, 4210],
        [2450, 2420, 2490, 2540, 2610, 2680, 2740, 2980, 3090, 3180, 3290, 3360],
        [3950, 3890, 4020, 4110, 4220, 4340, 4450, 4890, 5080, 5240, 5420, 5540],
        [680,  660,  690,  710,  730,  750,  780,  890,  940,  980,  1040, 1080]
    ])
    fig5, ax5 = plt.subplots(figsize=(10.5, 3.6))
    im = ax5.imshow(heat_matrix, cmap="YlOrRd", aspect="auto")
    ax5.set_xticks(np.arange(len(months_short)))
    ax5.set_yticks(np.arange(len(cont_labels)))
    ax5.set_xticklabels(months_short, fontweight="bold")
    ax5.set_yticklabels(cont_labels, fontweight="bold")
    ax5.set_title("Biểu Đồ 5: Heatmap Biến Động Chi Phí Bình Quân Theo Tháng & Loại Container (USD/Cont)", fontsize=10.5, fontweight="bold", color=PALETTE["navy"])
    for i in range(len(cont_labels)):
        for j in range(len(months_short)):
            val = heat_matrix[i, j]
            ax5.text(j, i, f"${val:,}", ha="center", va="center", color="white" if val > 3800 else "#0F172A", fontsize=8, fontweight="bold")
    fig5.colorbar(im, ax=ax5, pad=0.015)
    fig5.tight_layout()
    figs["fig5"] = fig5

    return figs


def generate_finance_pdf_bytes(df_fin: pd.DataFrame, figs: dict) -> bytes:
    """Xuất báo cáo tài chính tổng hợp từ df_finance và 5 biểu đồ sang PDF."""
    buf = BytesIO()
    with PdfPages(buf) as pdf:
        fig_tbl, ax_tbl = plt.subplots(figsize=(11.69, 8.27))
        ax_tbl.axis("off")
        ax_tbl.set_title(
            "BÁO CÁO TÀI CHÍNH XUẤT KHẨU & CẢNH BÁO NGÂN SÁCH – CÔNG TY CP THỰC PHẨM & NGK XYZ (2026)",
            fontsize=12, fontweight="bold", color=PALETTE["navy"], pad=16
        )
        cols = ["Thang", "Loai_Cont", "Doanh_Thu", "Cuoc_OF", "Local_Charges", "Tong_CP_Thuc_Te", "Ngan_Sach", "LN_Thuc_Te", "Canh_Bao"]
        tbl_df = df_fin[cols].copy()
        for c in ["Doanh_Thu", "Cuoc_OF", "Local_Charges", "Tong_CP_Thuc_Te", "Ngan_Sach", "LN_Thuc_Te"]:
            tbl_df[c] = tbl_df[c].apply(lambda v: f"${v:,.0f}")

        table = ax_tbl.table(
            cellText=tbl_df.values,
            colLabels=["Tháng", "Cont", "Doanh thu", "Cước O/F", "Local Charges", "Tổng CP", "Ngân sách", "LN Thực tế", "Cảnh báo"],
            loc="upper center",
            cellLoc="center"
        )
        table.auto_set_font_size(False)
        table.set_fontsize(8.5)
        table.scale(1.0, 1.45)
        for (r_idx, _), cell in table.get_celld().items():
            try:
                cell.get_text().set_parse_math(False)
            except AttributeError:
                pass
            if r_idx == 0:
                cell.set_facecolor(PALETTE["navy"])
                cell.get_text().set_color("white")
                cell.get_text().set_weight("bold")
            elif "Vượt" in str(cell.get_text().get_text()):
                cell.set_facecolor("#FFE4E6")
                cell.get_text().set_color(PALETTE["rose"])
                cell.get_text().set_weight("bold")

        pdf.savefig(fig_tbl, bbox_inches="tight")
        plt.close(fig_tbl)

        for key in ["fig1", "fig2", "fig3", "fig4", "fig5"]:
            if key in figs:
                pdf.savefig(figs[key], bbox_inches="tight")

    return buf.getvalue()


# ------------------------------------------------------------------------------
# 4. GIAO DIỆN CHÍNH 8 PHÂN HỆ XYZ FREIGHTHUB & AI AGENT PORTAL
# ------------------------------------------------------------------------------
def main():
    init_session_state()
    now_str = datetime.now().strftime("%d/%m/%Y • %H:%M:%S")

    # ---------------- SIDEBAR: PHÂN QUYỀN, AI COPILOT & THÊM NHANH (+) ----------------
    with st.sidebar:
        st.markdown("### 🚢 XYZ FREIGHTHUB")
        st.caption("Công ty CP Thực phẩm & Nước giải khát XYZ")
        role = st.selectbox(
            "Vai trò truy cập hiện tại:",
            [
                "Pricing Specialist & Booking Manager (ADMIN • BP. XNK)",
                "Export Sales / Assistant Sales",
                "Trưởng phòng XNK (TP. XNK)",
                "Kế toán trưởng (BP. Kế toán)",
                "Ban lãnh đạo (Ban Giám đốc)"
            ]
        )
        is_admin = "ADMIN" in role
        if is_admin:
            st.success("👑 Quyền ADMIN: Toàn quyền Thêm / Sửa / Xóa & Xuất bản")
        else:
            st.info("👁️ Chế độ Xem & Hỏi cước theo vai trò")

        usd_vnd = st.number_input("Tỷ giá quy đổi (USD → VNĐ):", value=25450, step=50)

        st.divider()
        st.markdown("#### 🤖 AI Pricing & Booking Copilot")
        copilot_q = st.text_input("Hỏi nhanh AI Copilot:", placeholder="VD: Cước Uzbekistan, Hamburg DDP...")
        if copilot_q:
            st.info(
                "**AI Copilot phản hồi:** Tuyến `VNSGN → DEHAM` (Hapag-Lloyd): 20'DC **$1,850** | 40'HC **$3,100** (DDP +420€/480€ Trucking + 165€ HQ Đức). "
                "Tuyến `VNSGN → UZTAS` (Sinotrans Sea-Rail): 20'DC **$3,650** | 40'HC **$5,400** (DDP +$280/$350 Trucking + $220 HQ)."
            )

        st.divider()
        st.markdown("#### ➕ Thêm Nhanh Master Data")
        with st.expander("+ Thêm Cảng Biển Mới (UN/LOCODE)"):
            p_loc = st.text_input("Mã UN/LOCODE (5 ký tự)", placeholder="VD: KHPNH").upper()
            p_iata = st.text_input("Mã IATA (3 ký tự)", placeholder="VD: PNH").upper()
            p_name = st.text_input("Tên cảng / điểm đến", placeholder="VD: Phnom Penh Port")
            p_ctry = st.text_input("Quốc gia", placeholder="VD: Campuchia")
            if st.button("Lưu cảng mới", use_container_width=True):
                if p_loc and p_name:
                    new_r = pd.DataFrame([{"UN/LOCODE": p_loc, "IATA": p_iata or p_loc[2:5], "Tên Cảng": p_name, "Quốc Gia": p_ctry or "Quốc tế", "Khu Vực": "Extended", "EU_Parity": False}])
                    st.session_state.ports_df = pd.concat([new_r, st.session_state.ports_df], ignore_index=True)
                    st.success(f"Đã thêm cảng {p_loc}!")

    # ---------------- HEADER & REAL-TIME CLOCK ----------------
    st.title("🚢 XYZ FREIGHTHUB & AI AGENT PORTAL")
    st.caption(f"**Vai trò:** {role}  |  🕒 **Thời gian thực truy cập:** `{now_str}`  |  Bộ phận Xuất nhập khẩu – Công ty CP Thực phẩm & Nước giải khát XYZ")

    tabs = st.tabs([
        "1. Yêu Cầu & AI Re-check",
        "2. Bảng Giá & Thị Trường",
        "3. Đặt Chỗ & Chốt Chặn 5 Phòng",
        "4. Vòng Đời & Trả Rỗng",
        "5. Biến Động Booking",
        "6. Báo Cáo Định Kỳ",
        "7. Admin Master Data (+)",
        "8. Báo Cáo Tài Chính & Ngân Sách"
    ])

    # ==========================================================================
    # TAB 1: QUY TRÌNH 3 BƯỚC HẰNG NGÀY (BƯỚC 1 -> BƯỚC 2 -> BƯỚC 3 RE-CHECK)
    # ==========================================================================
    with tabs[0]:
        st.subheader("Bước 1: Tổng Hợp Yêu Cầu Hỏi Cước Hằng Ngày (Sales / KTT / Ban Lãnh Đạo)")
        f1, f2, f3 = st.columns([2, 2, 1])
        flt_role = f1.selectbox("Lọc theo bộ phận:", ["Tất cả", "Export Sales", "Assistant Sales", "Kế toán trưởng", "Ban lãnh đạo"])
        flt_stat = f2.selectbox("Lọc theo trạng thái:", ["Tất cả", "⏳ Chờ lấy giá", "🔄 Đang lấy giá", "⚠ Đang Re-check", "✓ Đã báo giá"])

        with f3:
            st.write("")
            if st.button("➕ Tiếp nhận YC mới", use_container_width=True):
                st.session_state.inquiries.insert(0, {
                    "id": f"INQ-2026-{101 + len(st.session_state.inquiries)}",
                    "time": "Vừa xong",
                    "role": "Kế toán trưởng",
                    "sender": "Chị Lan (Kế toán trưởng)",
                    "prompt": "Check giúp chị giá cước 40'HC đi Rotterdam giao tận kho DDP tuần này để đối chiếu ngân sách L/C nhé.",
                    "pol": "VNSGN",
                    "pods": ["NLRTM"],
                    "mode": "FCL_DRY",
                    "term": "DDP",
                    "status": "PENDING"
                })
                st.rerun()

        status_label_map = {
            "PENDING": "⏳ Chờ lấy giá",
            "IN_PROGRESS": "🔄 Đang lấy giá",
            "RECHECKING": "⚠ Đang Re-check",
            "QUOTED": "✓ Đã báo giá"
        }

        for idx, inq in enumerate(st.session_state.inquiries):
            st_label = status_label_map.get(inq["status"], inq["status"])
            if flt_role != "Tất cả" and inq["role"] != flt_role:
                continue
            if flt_stat != "Tất cả" and st_label != flt_stat:
                continue

            with st.container(border=True):
                c1, c2, c3, c4 = st.columns([2, 4, 2, 2])
                c1.markdown(f"**`{inq['id']}`** • {inq['time']}\n\n🏷️ **{inq['sender']}**")
                c2.write(f"*{inq['prompt']}*")
                c3.markdown(f"Tuyến: **`{inq['pol']} → {', '.join(inq['pods'])}`**\n\nTerm: **{inq['term']}** • `{inq['mode']}`")

                with c4:
                    st.markdown(f"**Trạng thái:** {st_label}")
                    if inq["status"] == "PENDING":
                        if st.button("Xử lý & Lấy giá →", key=f"btn_proc_{inq['id']}", type="primary", use_container_width=True):
                            st.session_state.inquiries[idx]["status"] = "IN_PROGRESS"
                            st.session_state.active_inq_id = inq["id"]
                            st.rerun()
                    elif inq["status"] == "IN_PROGRESS":
                        st.button("🔄 Đang lấy giá (Đã nhận)", key=f"btn_inprog_{inq['id']}", disabled=True, use_container_width=True)
                    elif inq["status"] == "RECHECKING":
                        if st.button("🔍 Kiểm tra Re-check →", key=f"btn_rec_{inq['id']}", use_container_width=True):
                            st.session_state.active_inq_id = inq["id"]
                            st.toast(f"Đang mở kiểm tra Re-check cho {inq['id']} ở Bước 3!", icon="⚠️")
                    else:
                        if st.button("👁️ Xem lại giá đã báo", key=f"btn_view_{inq['id']}", use_container_width=True):
                            st.toast(f"Đã tải bảng giá chuẩn của {inq['id']}!", icon="✅")

        st.divider()
        st.subheader(f"Bước 2: Thiết Lập Thông Số Tuyến & Bộ Lọc 4 Quy Tắc Pricing XYZ (Đang xử lý: `{st.session_state.active_inq_id}`)")
        p_opts = [f"{r['UN/LOCODE']} ({r['IATA']}) - {r['Tên Cảng']}" for _, r in st.session_state.ports_df.iterrows()]
        b1, b2, b3, b4 = st.columns(4)
        sel_pol = b1.selectbox("Cảng xếp hàng (POL):", p_opts, index=0)
        sel_pods = b2.multiselect("Cảng dỡ hàng (POD - Đa điểm đến):", p_opts, default=[p_opts[3], p_opts[7]])
        sel_term = b3.selectbox("Điều kiện Incoterms:", ["DDP", "CIF", "CFR (CNF)", "FOB"], index=0)
        sel_mode = b4.selectbox("Loại hàng / Container:", [
            "FCL Khô (Auto 20'DC & 40'HC • Không hỏi GW)",
            "Container Lạnh (20'RF / 40'RH • Cắm điện & Phạt trễ)",
            "Hàng lẻ LCL / Air (Hỏi GW, DIM, Pallet)"
        ])

        if "Container Lạnh" in sel_mode:
            rc1, rc2 = st.columns(2)
            rc1.selectbox("Chọn cỡ Cont Lạnh bắt buộc:", ["40'RH (Cont lạnh 40ft cao)", "20'RF (Cont lạnh 20ft)"])
            rc2.text_input("Nhiệt độ cài đặt (°C):", value="+5°C")
        elif "LCL / Air" in sel_mode:
            lc1, lc2, lc3, lc4 = st.columns(4)
            gw = lc1.number_input("Gross Weight (kg):", value=185)
            dim_l = lc2.number_input("Dài (cm):", value=120)
            dim_w = lc3.number_input("Rộng (cm):", value=80)
            dim_h = lc4.number_input("Cao (cm):", value=110)
            cbm = (dim_l * dim_w * dim_h) / 1_000_000 * 2
            st.info(f"📦 Quy đổi tự động (2 kiện có Pallet): Thể tích = **{cbm:.2f} CBM** | Chargeable Weight Air = **{max(gw, cbm * 167):.1f} kg**")

        if st.button("🚀 Gửi RFQ Lấy Báo Giá Tự Động Tới Toàn Bộ Carrier / NVOCC / Forwarder / Broker", type="primary"):
            st.success(f"Đã phát hành RFQ tuyến {sel_pol.split()[0]} → {', '.join([p.split()[0] for p in sel_pods])} ({sel_term})!")

        st.divider()
        st.subheader("Bước 3: Nhận Báo Giá Đối Tác & Kiểm Tra Chéo Tự Động (AI Re-Check Engine)")
        for idx, q in enumerate(st.session_state.quotes):
            is_ok, issues = audit_quotation_rules(q, sel_term)
            with st.container(border=True):
                qc1, qc2, qc3 = st.columns([3, 2, 2])
                qc1.markdown(f"**[{q['Nhóm'].upper()}] {q['Đối Tác']}** • `{q['Tuyến']}`")
                qc2.markdown(f"20'DC: **${q['O/F 20\'DC']:,}** | 40'HC: **${q['O/F 40\'HC']:,}**")
                if is_ok and q["Trạng Thái"] == "VERIFIED":
                    qc3.success("✓ Đạt chuẩn (Verified)")
                else:
                    qc3.error("⚠ Sai / Thiếu thông tin (Cần Re-check)")

                st.caption(f"Transit: {q['Transit']} | Local POL: {q['Local POL']} | LCC POD: {q['LCC POD'] or 'Thiếu'} | Valid: {q['Valid Date'] or 'Thiếu'}")
                if sel_term == "DDP":
                    st.caption(f"🚚 Mở rộng DDP: {q['DDP Dest'] or 'Thiếu chi phí Trucking at DEST'}")

                ac1, ac2 = st.columns(2)
                if is_ok and q["Trạng Thái"] == "VERIFIED":
                    if ac1.button(f"📤 Gửi Báo Giá Cho Sales / KTT / BLĐ ({q['ID']})", key=f"send_{q['ID']}"):
                        st.success(f"Đã phát hành báo giá {q['Đối Tác']} tới người yêu cầu!")
                else:
                    err_txt = " ; ".join(issues) if issues else q["Lỗi Thiếu"]
                    st.warning(f"Lỗi phát hiện: {err_txt}")
                    if ac1.button(f"🔄 Gửi Email Yêu Cầu Đối Tác Re-check ({q['ID']})", key=f"rec_{q['ID']}"):
                        st.info(f"n8n đã tự động gửi email yêu cầu {q['Đối Tác']} bổ sung LCC POD, phí ENS & Valid Date.")
                    if ac2.button(f"✓ Cập Nhật Đã Re-check Đủ ({q['ID']})", key=f"fix_{q['ID']}"):
                        st.session_state.quotes[idx]["LCC POD"] = "D/O 80€ • THC 240€ • ISPS 18€"
                        st.session_state.quotes[idx]["Valid Date"] = "2026-12-25"
                        st.session_state.quotes[idx]["Freetime"] = "7d POL / 14d Combined POD"
                        st.session_state.quotes[idx]["DDP Dest"] = "Trucking kho 22113 Hamburg: 410€/470€ • HQ Đức: 165€"
                        st.session_state.quotes[idx]["Trạng Thái"] = "VERIFIED"
                        st.session_state.quotes[idx]["Lỗi Thiếu"] = ""
                        st.rerun()

    # ==========================================================================
    # TAB 2: CẬP NHẬT BẢNG GIÁ (NGÀY/TUẦN/THÁNG/QUÝ) & SO SÁNH THỊ TRƯỜNG
    # ==========================================================================
    with tabs[1]:
        st.subheader("Cập Nhật Giá Cước Định Kỳ & So Sánh Biến Động Thị Trường")
        mc1, mc2 = st.columns(2)
        cycle = mc1.selectbox("Chu kỳ bảng giá:", ["Hằng Ngày (Spot)", "Hằng Tuần (Weekly)", "Hằng Tháng (Monthly)", "Hằng Quý (Quarterly)"], index=1)
        mkt_kw = mc2.text_input("Tìm tuyến cảng hoặc hãng tàu:")

        df_mkt = st.session_state.market_rates_df.copy()
        if mkt_kw:
            df_mkt = df_mkt[df_mkt.apply(lambda r: mkt_kw.lower() in str(r.values).lower(), axis=1)]

        if is_admin:
            st.caption("👑 **Chế độ Admin:** Nhấp đúp vào ô bất kỳ để chỉnh sửa giá hoặc thêm dòng mới ở cuối bảng.")
            edited_mkt = st.data_editor(df_mkt, num_rows="dynamic", use_container_width=True, key="mkt_editor")
            if not mkt_kw:
                st.session_state.market_rates_df = edited_mkt
        else:
            st.dataframe(df_mkt, use_container_width=True, hide_index=True)

        bc1, bc2 = st.columns(2)
        if is_admin and bc1.button(f"📢 Phát Hành Bảng Giá {cycle} Cho Sales & Phòng Ban", use_container_width=True, type="primary"):
            st.success(f"Đã phát hành bảng giá {cycle} tới Export Sales, Assistant Sales, TP. XNK, Kế toán & Ban lãnh đạo!")
        bc2.download_button(
            "📥 Xuất So Sánh Thị Trường (.CSV)",
            data=df_mkt.to_csv(index=False).encode("utf-8-sig"),
            file_name=f"So_Sanh_Gia_Thi_Truong_{cycle.split()[0]}.csv",
            mime="text/csv",
            use_container_width=True
        )

    # ==========================================================================
    # TAB 3: ĐẶT CHỖ & CHỐT CHẶN 5 PHÒNG BAN (HITL)
    # ==========================================================================
    with tabs[2]:
        st.subheader("Chốt Chặn 5 Phòng Ban & 3 Quy Tắc Submit Booking Theo Kênh Đối Tác")
        cols_gate = st.columns(5)
        for idx, (dept_name, checked) in enumerate(st.session_state.compliance_depts.items()):
            st.session_state.compliance_depts[dept_name] = cols_gate[idx].checkbox(dept_name, value=checked, key=f"chk_dept_{idx}")

        if st.button("✅ Đồng bộ 5/5 xác nhận liên phòng ban"):
            for k in st.session_state.compliance_depts:
                st.session_state.compliance_depts[k] = True
            st.rerun()

        st.divider()
        bk_c1, bk_c2, bk_c3 = st.columns(3)
        bk_channel = bk_c1.selectbox("1. Kênh gửi Booking:", [
            "Kênh 1: Qua Forwarder / Broker (CIF/CFR/DDP/FOB)",
            "Kênh 2: Trực tiếp Carrier / NVOCC (Chỉ Term FOB)",
            "Kênh 3: Hàng lẻ LCL Sea / Air (Hàng mẫu)"
        ])
        bk_term = bk_c2.selectbox("2. Điều kiện Incoterms:", ["DDP", "CIF", "CFR (CNF)", "FOB"])
        bk_partner = bk_c3.text_input("3. Đối tác nhận Booking:", value="Kuehne+Nagel (KN) - Forwarder")

        if "Kênh 1" in bk_channel and bk_term == "DDP":
            st.text_input("Warehouse Address tại DEST (Bắt buộc DDP):", value="Europa-Allee Logistics Park, Billbrookdeich 112, 22113 Hamburg, Germany")
        elif "Kênh 2" in bk_channel:
            st.info("📌 Quy tắc Booking 2 (Carrier/NVOCC - Chỉ Term FOB): Bắt buộc đủ 14 trường (Shipper, Cnee, Notify, Số hợp đồng, Người thanh toán...).")
            f_c1, f_c2 = st.columns(2)
            f_c1.text_input("Số Hợp Đồng Hãng Tàu (Service Contract):", value="SC-HLCU-DE-889412")
            f_c2.text_input("Người thanh toán cước (Freight Payer):", value="CONSIGNEE - FRESH WORLD IMPORT GMBH (FREIGHT COLLECT)")
        elif "Kênh 3" in bk_channel:
            st.text_input("GW / DIM / Quy cách Pallet (Hàng mẫu):", value="185 KGS • 02 Kiện (120×80×110 cm = 2.11 CBM) • CÓ PALLET")

        all_gate_ok = all(st.session_state.compliance_depts.values())
        if st.button("🚀 Duyệt & Submit Booking Chính Thức (HITL)", disabled=not all_gate_ok, type="primary"):
            st.success("Đã Submit Booking thành công & phân phối Booking Confirmation tới 8 vị trí BP. XNK!")

    # ==========================================================================
    # TAB 4: VÒNG ĐỜI LÔ HÀNG & TRẢ CONTAINER RỖNG
    # ==========================================================================
    with tabs[3]:
        st.subheader("Giám Sát Vòng Đời 7 Giai Đoạn & Hạn Trả Container Rỗng (DEM/DET)")
        st.markdown("**Số Booking:** `HLCUSGN261209452` • **Tuyến:** `VNSGN → DEHAM (Kho 22113 Hamburg)` • **Term:** `DDP` • **Free DEM/DET còn lại:** `11/14 ngày`")
        stages = [
            "1. Thanh toán phí nâng hạ Eport & phát hành lệnh cấp container rỗng (Eport & Điều độ)",
            "2. Kéo container rỗng về nhà máy XYZ đóng hàng & niêm phong chì Seal (Kho & Đóng cont)",
            "3. Phát hành SI, VGM, Invoice, Packing List, Health Cert & C/O Form EUR.1 (Chứng từ & C/O)",
            "4. Hạ bãi CY Cát Lái, thông quan tờ khai, thanh lý hải quan & vào sổ tàu (Hải quan & OPS)",
            "5. Tàu khởi hành (ETD) & giám sát hành trình quốc tế tới cảng đích (AI Tracking)",
            "6. Thông quan nhập khẩu & giao hàng tận kho DDP cho khách hàng (Đại lý nước đến & Sales)",
            "7. Đối soát toàn bộ chi phí với Kế toán trưởng, báo cáo Lãnh đạo & trả container rỗng (Empty Return)"
        ]
        cur_st = st.session_state.shipment_stage
        st.progress(min(cur_st, 7) / 7, text=f"Tiến độ hiện tại: Hoàn tất {cur_st}/7 giai đoạn")
        for i, s_txt in enumerate(stages):
            if i < cur_st:
                st.success(f"✓ {s_txt}")
            elif i == cur_st:
                st.info(f"▶ {s_txt} (Đang thực hiện)")
            else:
                st.write(f"○ {s_txt}")

        if st.button("Cập nhật sang giai đoạn tiếp theo →"):
            if st.session_state.shipment_stage < 7:
                st.session_state.shipment_stage += 1
                st.rerun()

    # ==========================================================================
    # TAB 5: BIẾN ĐỘNG BOOKING (HOLD / REVISED / CANCELLED / REROUTE)
    # ==========================================================================
    with tabs[4]:
        st.subheader("Trung Tâm Xử Lý Biến Động Booking (Hold / Revised / Cancelled / Reroute)")
        exc_flt = st.selectbox("Lọc loại biến động:", ["ALL", "HOLD", "REVISED", "CANCELLED", "REROUTE"])
        for idx, exc in enumerate(st.session_state.exceptions_list):
            if exc_flt != "ALL" and exc["type"] != exc_flt:
                continue
            with st.container(border=True):
                ec1, ec2 = st.columns([4, 1])
                ec1.markdown(f"**`[{exc['type']}]` {exc['bkNo']}** • {exc['route']}")
                ec1.write(f"**Before:** {exc['before']}  →  **After:** {exc['after']}")
                ec1.caption(f"Hành động AI Agent: {exc['note']}")
                if not exc["resolved"]:
                    if ec2.button("✓ Đồng bộ 8 vị trí XNK", key=f"exc_btn_{exc['id']}"):
                        st.session_state.exceptions_list[idx]["resolved"] = True
                        st.rerun()
                else:
                    ec2.success("Đã đồng bộ")

    # ==========================================================================
    # TAB 6: BÁO CÁO ĐỊNH KỲ (NGÀY / TUẦN / THÁNG / QUÝ / NĂM)
    # ==========================================================================
    with tabs[5]:
        st.subheader("Hệ Thống Tổng Hợp Báo Cáo Định Kỳ Trình TP. XNK, Kế Toán Trưởng & Ban Lãnh Đạo")
        rc1, rc2 = st.columns(2)
        rep_period = rc1.selectbox("Kỳ báo cáo:", ["Cuối Ngày", "Cuối Tuần", "Cuối Tháng", "Cuối Quý", "Cuối Năm"], index=2)
        rep_target = rc2.selectbox("Đối tượng nhận:", ["Tổng hợp (TP. XNK + Kế toán trưởng + Ban lãnh đạo)", "Trưởng phòng XNK", "Kế toán trưởng", "Ban lãnh đạo"])

        mult = {"Cuối Ngày": 1, "Cuối Tuần": 5, "Cuối Tháng": 22, "Cuối Quý": 65, "Cuối Năm": 260}[rep_period]
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Tổng Yêu Cầu Hỏi Giá", f"{14 * mult:,} YC", "SLA TB: 21 giây")
        m2.metric("Booking Đã Submit", f"{4 * mult:,} Lô", "100% đạt chốt chặn")
        m3.metric("Tổng Ngân Sách Cước", f"${16450 * mult:,}", f"~{(16450 * mult * usd_vnd)/1e6:,.0f} tr₫")
        m4.metric("Biên Lợi Nhuận / Tiết Kiệm", f"+${1180 * mult:,}", "0$ phí phạt DEM/DET")

        rep_df = pd.DataFrame([
            {"Tuyến Thị Trường": "Châu Âu (Hamburg, Rotterdam, Antwerp)", "Số Lô": 2 * mult, "Buying (USD)": 6860 * mult, "Selling (USD)": 7400 * mult, "Margin (USD)": 540 * mult},
            {"Tuyến Thị Trường": "Bắc Mỹ (LA, NY, Chicago IPI DDP)", "Số Lô": 1 * mult, "Buying (USD)": 4520 * mult, "Selling (USD)": 4850 * mult, "Margin (USD)": 330 * mult},
            {"Tuyến Thị Trường": "Trung Á & Nội Á (Tashkent, Busan, SIN)", "Số Lô": 1 * mult, "Buying (USD)": 3890 * mult, "Selling (USD)": 4200 * mult, "Margin (USD)": 310 * mult},
        ])
        st.dataframe(rep_df, use_container_width=True, hide_index=True)
        st.download_button(
            f"📥 Xuất Báo Cáo {rep_period} (.CSV) gửi {rep_target}",
            data=rep_df.to_csv(index=False).encode("utf-8-sig"),
            file_name=f"Bao_Cao_Dinh_Ky_XYZ_{rep_period.replace(' ', '_')}.csv",
            mime="text/csv"
        )

    # ==========================================================================
    # TAB 7: ADMIN QUẢN TRỊ MASTER DATA (+)
    # ==========================================================================
    with tabs[6]:
        st.subheader("Quản Trị Danh Mục Dữ Liệu Đầu Vào (Master Data)")
        md_kw = st.text_input("Tìm kiếm nhanh mã cảng, tên cảng, quốc gia hoặc đối tác:")
        df_p = st.session_state.ports_df
        if md_kw:
            df_p = df_p[df_p.apply(lambda r: md_kw.lower() in str(r.values).lower(), axis=1)]

        st.markdown("**1. Danh mục Cảng biển (UN/LOCODE & IATA):**")
        if is_admin and not md_kw:
            st.session_state.ports_df = st.data_editor(df_p, num_rows="dynamic", use_container_width=True, key="md_ports_ed")
        else:
            st.dataframe(df_p, use_container_width=True, hide_index=True)

        st.markdown("**2. Danh mục Hãng tàu / NVOCC / Forwarder / Broker:**")
        if is_admin and not md_kw:
            st.session_state.partners_df = st.data_editor(st.session_state.partners_df, num_rows="dynamic", use_container_width=True, key="md_partners_ed")
        else:
            st.dataframe(st.session_state.partners_df, use_container_width=True, hide_index=True)

    # ==========================================================================
    # TAB 8: BÁO CÁO TÀI CHÍNH, 5 BIỂU ĐỒ MATPLOTLIB, HEATMAP & XUẤT CSV/PDF
    # ==========================================================================
    with tabs[7]:
        st.subheader("Phân Hệ Báo Cáo Tài Chính, Nhập Chi Phí Thực Tế & Cảnh Báo Ngân Sách")

        # Form nhập chi phí thực tế từ người dùng
        with st.expander("➕ Nhập Chi Phí Thực Tế & Ngưỡng Ngân Sách Dự Kiến Vào Dashboard", expanded=True):
            with st.form("finance_update_form"):
                fc1, fc2, fc3, fc4 = st.columns(4)
                sel_m = fc1.selectbox("Tháng báo cáo:", st.session_state.df_finance["Thang"].tolist(), index=11)
                sel_c = fc2.selectbox("Loại Container:", ["40'HC", "20'DC", "40'RH", "20'RF", "LCL/Air"])
                in_rev = fc3.number_input("Doanh thu thực tế (USD):", value=495000, step=1000)
                in_bud = fc4.number_input("Ngân sách dự kiến (USD):", value=412000, step=1000)

                fc5, fc6, fc7, fc8 = st.columns(4)
                in_of = fc5.number_input("Chi phí O/F thực tế ($):", value=304000, step=1000)
                in_lcc = fc6.number_input("Chi phí Local Charges ($):", value=84500, step=500)
                in_ddp = fc7.number_input("Chi phí DDP / Khác ($):", value=42500, step=500)
                fc8.write("")
                submitted = fc8.form_submit_button("🔄 Cập Nhật Số Liệu", use_container_width=True, type="primary")
                if submitted:
                    idx = st.session_state.df_finance[st.session_state.df_finance["Thang"] == sel_m].index
                    st.session_state.df_finance.loc[idx, ["Loai_Cont", "Doanh_Thu", "Cuoc_OF", "Local_Charges", "Phi_DDP", "Ngan_Sach"]] = [
                        sel_c, in_rev, in_of, in_lcc, in_ddp, in_bud
                    ]
                    st.rerun()

        df_fin = compute_finance_dataframe(st.session_state.df_finance)
        over_df = df_fin[df_fin["Chenh_Lech_Ngan_Sach"] > 0]

        # Cảnh báo tự động khi vượt ngưỡng ngân sách
        if not over_df.empty:
            st.error(
                f"🚨 **CẢNH BÁO VƯỢT NGƯỠNG NGÂN SÁCH:** Phát hiện **{len(over_df)} tháng** ({', '.join(over_df['Thang'].tolist())}) "
                f"có chi phí thực tế vượt ngân sách dự kiến! Nguyên nhân chính: Phụ phí mùa cao điểm PSS/GRI và Local Charges tăng mạnh vào Q3–Q4."
            )
        else:
            st.success("✓ Kiểm soát ngân sách tốt: Toàn bộ 12 tháng đều nằm trong ngưỡng ngân sách dự kiến.")

        # 6 Chỉ số KPIs tài chính
        fk1, fk2, fk3, fk4, fk5, fk6 = st.columns(6)
        fk1.metric("Tổng Doanh Thu", f"${df_fin['Doanh_Thu'].sum():,}")
        fk2.metric("Tổng CP Thực Tế", f"${df_fin['Tong_CP_Thuc_Te'].sum():,}", f"NS: ${df_fin['Ngan_Sach'].sum():,}", delta_color="inverse")
        fk3.metric("Lợi Nhuận Thực Tế", f"${df_fin['LN_Thuc_Te'].sum():,}", f"Dự báo: ${df_fin['LN_Du_Bao'].sum():,}")
        fk4.metric("Biên LN Trung Bình", f"{df_fin['Bien_LN_Pct'].mean():.1f}%")
        fk5.metric("ROI Logistics TB", f"{df_fin['ROI_Logistics_Pct'].mean():.1f}%")
        fk6.metric("Tỷ Trọng Local Chg", f"{df_fin['Ty_Trong_LCC_Pct'].mean():.1f}%", f"${df_fin['Local_Charges'].sum():,}")

        # Vẽ 5 biểu đồ Matplotlib đồng nhất màu sắc
        figs = build_five_finance_charts(df_fin)
        row1_c1, row1_c2 = st.columns(2)
        row1_c1.pyplot(figs["fig1"])
        row1_c2.pyplot(figs["fig2"])

        row2_c1, row2_c2 = st.columns(2)
        row2_c1.pyplot(figs["fig3"])
        row2_c2.pyplot(figs["fig4"])

        row3_c1, row3_c2 = st.columns([3, 2])
        row3_c1.pyplot(figs["fig5"])
        with row3_c2:
            st.markdown("#### 📊 Phân Tích Cao Điểm & Tối Ưu Ngân Sách")
            peak_df = df_fin[df_fin["Cao_Diem"] == True]
            low_df = df_fin[df_fin["Cao_Diem"] == False]
            lcc_inc = ((peak_df["Local_Charges"].mean() - low_df["Local_Charges"].mean()) / low_df["Local_Charges"].mean()) * 100
            st.info(
                f"• **Lợi nhuận cao điểm (T8–T12):** Đạt **${peak_df['LN_Thuc_Te'].sum():,}**.\n\n"
                f"• **Xu hướng Local Charges:** Giai đoạn cao điểm tăng **+{lcc_inc:.1f}%** so với T1–T7 do tăng phí THC, DEM/DET và cắm điện cont lạnh.\n\n"
                f"• **Đề xuất tối ưu:** Ký hợp đồng giá cố định NAC cho 70% sản lượng `40'HC` trước tháng 7; đàm phán tăng Freetime POD lên 14–21 ngày; tăng dự phòng ngân sách Q3–Q4 thêm +12%."
            )

        st.markdown("#### Bảng Dữ Liệu Tài Chính Chi Tiết (`df_finance`)")
        st.dataframe(df_fin, use_container_width=True, hide_index=True)

        # Nút xuất CSV, PDF & Lưu Google Drive
        dl1, dl2, dl3 = st.columns(3)
        dl1.download_button(
            "📥 Lưu Dữ Liệu CSV (df_finance)",
            data=df_fin.to_csv(index=False).encode("utf-8-sig"),
            file_name="df_finance_XYZ_FreightHub_2026.csv",
            mime="text/csv",
            use_container_width=True
        )
        pdf_data = generate_finance_pdf_bytes(df_fin, figs)
        dl2.download_button(
            "📄 Xuất & Tải Báo Cáo PDF Tổng Hợp",
            data=pdf_data,
            file_name="Bao_Cao_Tai_Chinh_Tong_Hop_XYZ_2026.pdf",
            mime="application/pdf",
            use_container_width=True
        )
        if dl3.button("☁️ Lưu Tự Động Vào Google Drive / Thư Mục Báo Cáo", use_container_width=True):
            drive_dir = "/content/drive/MyDrive/XYZ_FreightHub_Reports" if os.path.exists("/content/drive/MyDrive") else os.path.join(os.getcwd(), "XYZ_FreightHub_Reports")
            os.makedirs(drive_dir, exist_ok=True)
            df_fin.to_csv(os.path.join(drive_dir, "df_finance_XYZ_FreightHub_2026.csv"), index=False, encoding="utf-8-sig")
            with open(os.path.join(drive_dir, "Bao_Cao_Tai_Chinh_Tong_Hop_XYZ_2026.pdf"), "wb") as f_pdf:
                f_pdf.write(pdf_data)
            st.success(f"Đã lưu đồng bộ CSV & PDF tại: `{drive_dir}`")

        for f_obj in figs.values():
            plt.close(f_obj)


if __name__ == "__main__":
    main()