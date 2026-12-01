from pathlib import Path

import streamlit as st

UI_DIR = Path(__file__).resolve().parent
LOGO = UI_DIR / "logo.svg"
LOGO_ICON = UI_DIR / "logo_icon.svg"

# Màu chủ đạo (đồng bộ với .streamlit/config.toml)
NAVY = "#0F1E46"
PRIMARY = "#2563EB"


def apply_brand():
    """Logo ở đầu thanh bên (thay cho tiêu đề chữ)."""
    st.logo(str(LOGO), size="large", icon_image=str(LOGO_ICON))


def apply_custom_css():
    # Chỉ dùng phông hệ thống (Segoe UI trên Windows): chạy được khi không có Internet.
    st.markdown(
        """
        <style>
        footer, #MainMenu, .stDeployButton, [data-testid="stAppDeployButton"] {display: none !important;}
        header[data-testid="stHeader"] {background: transparent !important;}

        html, body, [data-testid="stAppViewContainer"] {
            font-family: "Segoe UI", -apple-system, BlinkMacSystemFont, Roboto, "Helvetica Neue", Arial, sans-serif !important;
            -webkit-font-smoothing: antialiased;
        }

        /* ---------- Nội dung chính ---------- */
        .block-container {padding-top: 2.6rem; padding-bottom: 2.5rem; max-width: 1280px;}

        h1 {
            font-size: 1.85rem !important; font-weight: 700 !important; color: #0F172A !important;
            letter-spacing: -0.02em !important; line-height: 1.25 !important; margin-bottom: 0.1rem !important;
        }
        /* vạch nhấn dưới tiêu đề trang */
        [data-testid="stMainBlockContainer"] h1::after {
            content: ""; display: block; width: 56px; height: 4px; margin-top: 0.55rem;
            border-radius: 4px; background: linear-gradient(90deg, #2563EB, #38BDF8);
        }
        h2, h3 {font-size: 1.2rem !important; font-weight: 650 !important; color: #1E3A8A !important; letter-spacing: -0.01em !important;}
        .stMarkdown p {color: #334155; line-height: 1.55;}
        [data-testid="stCaptionContainer"] {color: #64748B !important; font-size: 0.9rem !important;}

        /* Nút */
        .stButton > button, .stDownloadButton > button, .stFormSubmitButton > button {
            font-weight: 600; transition: transform .15s ease, box-shadow .15s ease;
        }
        .stButton > button:hover, .stDownloadButton > button:hover, .stFormSubmitButton > button:hover {
            transform: translateY(-1px); box-shadow: 0 6px 14px -6px rgba(37, 99, 235, .45);
        }
        button[kind="primary"], button[data-testid="stBaseButton-primary"] {
            background: linear-gradient(135deg, #2563EB, #1D4ED8) !important; border: none !important;
        }

        /* Thẻ số liệu */
        [data-testid="stMetric"] {
            background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 14px;
            padding: 1.05rem 1.2rem; min-height: 104px; position: relative; overflow: hidden;
            box-shadow: 0 1px 2px rgba(15, 23, 42, .04), 0 6px 16px -10px rgba(15, 23, 42, .18);
            transition: transform .18s ease, box-shadow .18s ease;
        }
        [data-testid="stMetric"]::before {
            content: ""; position: absolute; inset: 0 auto 0 0; width: 4px;
            background: linear-gradient(180deg, #2563EB, #38BDF8);
        }
        [data-testid="stMetric"]:hover {transform: translateY(-2px); box-shadow: 0 12px 24px -12px rgba(15, 23, 42, .28);}
        [data-testid="stMetricLabel"] {font-size: .85rem !important; font-weight: 600 !important; color: #64748B !important;}
        [data-testid="stMetricValue"] {font-size: 1.8rem !important; font-weight: 750 !important; color: #0F172A !important;}

        /* Khung viền, bảng, mục mở rộng, thông báo */
        [data-testid="stVerticalBlockBorderWrapper"] {
            background: #FFFFFF; border-radius: 14px !important;
            box-shadow: 0 1px 2px rgba(15, 23, 42, .04), 0 8px 20px -14px rgba(15, 23, 42, .2);
        }
        [data-testid="stDataFrame"] {border-radius: 12px !important; overflow: hidden; border: 1px solid #E2E8F0;}
        [data-testid="stExpander"] details {border-radius: 12px !important; background: #FFFFFF;}
        [data-testid="stAlert"] {border-radius: 12px !important;}
        hr, [data-testid="stDivider"] {border: none !important; border-top: 1px solid #E2E8F0 !important; margin: 1.2rem 0 !important;}

        /* Thẻ (tabs) dạng viên thuốc */
        .stTabs [data-baseweb="tab-list"] {gap: .35rem; background: #E9EEF8; padding: .3rem; border-radius: 12px; width: fit-content;}
        .stTabs [data-baseweb="tab"] {border-radius: 9px; padding: .35rem .95rem; height: auto;}
        .stTabs [aria-selected="true"] {background: #FFFFFF !important; box-shadow: 0 1px 3px rgba(15, 23, 42, .12);}
        .stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] {display: none;}

        /* ---------- Thanh bên ---------- */
        [data-testid="stSidebar"] {background: linear-gradient(180deg, #0F1E46 0%, #12275C 100%) !important;}
        [data-testid="stSidebarHeader"] {padding-top: 1.1rem;}
        [data-testid="stSidebarHeader"] img {height: 2.6rem !important; max-width: 100%;}
        [data-testid="stSidebar"] [data-testid="stCaptionContainer"],
        [data-testid="stSidebar"] .stMarkdown p {color: #A9B8D6 !important;}
        [data-testid="stSidebarNav"] [data-testid="stNavSectionHeader"],
        [data-testid="stSidebarNav"] header {
            color: #7F93BE !important; font-size: .72rem !important; font-weight: 700 !important;
            letter-spacing: .08em; text-transform: uppercase; margin-top: .9rem;
        }
        [data-testid="stSidebarNav"] a {border-radius: 10px !important; margin: 1px 0; transition: background .15s ease;}
        [data-testid="stSidebarNav"] a span {color: #D6DEEF !important; font-weight: 500;}
        [data-testid="stSidebarNav"] a:hover {background: rgba(255, 255, 255, .07) !important;}
        [data-testid="stSidebarNav"] a[aria-current="page"] {
            background: linear-gradient(90deg, rgba(37, 99, 235, .95), rgba(37, 99, 235, .55)) !important;
            box-shadow: 0 6px 16px -8px rgba(37, 99, 235, .9);
        }
        [data-testid="stSidebarNav"] a[aria-current="page"] span {color: #FFFFFF !important; font-weight: 650;}
        [data-testid="stSidebarCollapsedControl"] button {background: #FFFFFF; border-radius: 10px; box-shadow: 0 2px 8px rgba(15, 23, 42, .15);}

        /* ---------- Trang đăng nhập ---------- */
        .sa-login-brand {text-align: center; margin: 2.2rem 0 1.2rem;}
        .sa-login-brand img {height: 64px;}
        .sa-login-brand .t {font-size: 1.5rem; font-weight: 750; color: #0F172A; margin-top: .6rem; letter-spacing: -0.01em;}
        .sa-login-brand .s {color: #64748B; font-size: .92rem; margin-top: .15rem;}
        [data-testid="stForm"] {
            background: #FFFFFF; border: 1px solid #E2E8F0 !important; border-radius: 16px !important;
            padding: 1.4rem 1.5rem !important; box-shadow: 0 18px 40px -24px rgba(15, 23, 42, .35);
        }

        @media (max-width: 768px) {
            .block-container {padding: 2.4rem .9rem 1.5rem;}
            h1 {font-size: 1.5rem !important;}
            [data-testid="stMetric"] {min-height: 88px; padding: .8rem .95rem;}
            .stTabs [data-baseweb="tab-list"] {width: 100%; overflow-x: auto;}
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
