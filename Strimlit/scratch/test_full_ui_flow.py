import sys, os, types
sys.path.insert(0, ".")

from unittest.mock import MagicMock

sys.modules["folium"] = MagicMock()
sys.modules["streamlit_folium"] = MagicMock()
sys.modules["plotly"] = MagicMock()
sys.modules["plotly.graph_objects"] = MagicMock()
sys.modules["plotly.subplots"] = MagicMock()

st_mod = types.ModuleType("streamlit")
comp_mod = types.ModuleType("streamlit.components")
v1_mod = types.ModuleType("streamlit.components.v1")
v1_mod.html = lambda *a, **kw: None
comp_mod.v1 = v1_mod
st_mod.components = comp_mod

sys.modules["streamlit"] = st_mod
sys.modules["streamlit.components"] = comp_mod
sys.modules["streamlit.components.v1"] = v1_mod

class MockContainer:
    def __enter__(self): return self
    def __exit__(self, *args): pass

class MockExpander:
    def __init__(self, title, expanded=False):
        self.title = title
    def __enter__(self): return self
    def __exit__(self, *args): pass

class MockUploadedFile:
    def __init__(self, name, filepath):
        self.name = name
        with open(filepath, "rb") as f:
            self._bytes = f.read()
    def getvalue(self):
        return self._bytes

uploaded_file_obj = None
button_clicked = False
captured_markdown = []

st_mod.set_page_config = lambda **kw: None
st_mod.sidebar = MockContainer()
st_mod.container = lambda **kw: MockContainer()
st_mod.expander = lambda title, expanded=False: MockExpander(title, expanded)
st_mod.columns = lambda n, **kw: [MockContainer() for _ in range(n if isinstance(n, int) else len(n))]
st_mod.radio = lambda label, options, **kw: options[0]
st_mod.button = lambda label, key=None, disabled=False: button_clicked if "go" in str(key) else False
st_mod.file_uploader = lambda label, **kw: uploaded_file_obj
st_mod.markdown = lambda text, *a, **kw: captured_markdown.append(str(text))
st_mod.write = lambda *a, **kw: None
st_mod.toast = lambda *a, **kw: None
st_mod.caption = lambda *a, **kw: None
st_mod.info = lambda *a, **kw: None
st_mod.error = lambda *a, **kw: print("ERROR:", a)
st_mod.progress = lambda *a, **kw: MagicMock()
st_mod.plotly_chart = lambda *a, **kw: None
st_mod.dataframe = lambda *a, **kw: None

session_dict = {"page": "landing"}
class MockSessionState(dict):
    def __getattr__(self, item):
        return self.get(item)
    def __setattr__(self, key, value):
        self[key] = value

st_mod.session_state = MockSessionState(session_dict)

import app

# Skenario 1: Upload dataset di user page, belum klik Mulai Prediksi
p_sample = r"C:\Users\TOSHIBA\Documents\SIstem Informasi\Skripsi\Draft Skripsi\FORECASTING\dataset\sayaicona cholil dataset.xlsx"
uploaded_file_obj = MockUploadedFile("sayaicona cholil dataset.xlsx", p_sample)
button_clicked = False
captured_markdown.clear()

app.st.session_state.role = "User"
app.user_page()
print("Skenario 1 - User markdown containing 'dinfo':")
dinfos_user = [m for m in captured_markdown if "dinfo" in m]
for m in dinfos_user:
    print(" ", m)
assert any("Makam Syaikhona Kholil" in m for m in dinfos_user), "Auto detection failed for User page!"
assert any("Mulai Prediksi" in m for m in dinfos_user), "Prompt click prediction failed!"

# Skenario 2: Upload dataset di admin page, belum klik Mulai Prediksi
captured_markdown.clear()
app.st.session_state.role = "Admin"
app.admin_page()
print("\nSkenario 2 - Admin markdown containing 'dinfo':")
dinfos_admin = [m for m in captured_markdown if "dinfo" in m]
for m in dinfos_admin:
    print(" ", m)
assert any("Makam Syaikhona Kholil" in m for m in dinfos_admin), "Auto detection failed for Admin page!"
assert any("Metode terpilih" in m for m in dinfos_admin), "Method info failed for Admin page!"

print("\nAll automated detection and prompt tests PASSED successfully!")
