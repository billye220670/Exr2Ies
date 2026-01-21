# EXR to IES Converter - Project Memory

## 项目概述

将 OpenEXR 光照贴图转换为 IES 光度数据文件的 Web 应用，用于 3D 照明软件（Unreal Engine、Blender 等）。

## 技术栈

- **Backend**: Python 3.11 + Flask 3.0
- **Frontend**: Vite 5 + React 18
- **EXR处理**: OpenEXR 3.4
- **依赖管理**: pip (backend), npm (frontend)

## 项目结构

```
IESTEST/
├── backend/
│   ├── app.py                    # Flask API (端口 5000)
│   ├── config.py                 # 配置参数
│   ├── requirements.txt          # Python 依赖
│   ├── converters/
│   │   ├── exr_reader.py        # OpenEXR 读取
│   │   ├── converter.py         # 核心转换逻辑 ⚠️ 坐标映射关键
│   │   └── ies_writer.py        # IES 文件生成
│   ├── utils/
│   │   └── file_handler.py      # 文件上传/验证
│   ├── uploads/                  # 临时文件目录
│   ├── debug_mapping.py         # 坐标映射调试脚本
│   ├── generate_test_exr.py     # 生成测试 EXR
│   └── test_*.py                # 测试脚本
├── frontend/
│   ├── src/
│   │   ├── App.jsx              # 主组件
│   │   ├── components/          # UI 组件
│   │   └── services/api.js      # API 客户端
│   ├── vite.config.js           # Vite 配置 (代理到 5000)
│   └── package.json
└── testIES.exr                  # 测试文件 (2048x1024)
```

## 核心算法 - 坐标映射

### ⚠️ 关键：等距长方投影 → IES 映射

**文件**: `backend/converters/converter.py:35` - `angle_to_pixel()`

```python
# 正确的映射公式
x = (h_angle / 360.0) * (width - 1)
y = (1.0 - v_angle / 180.0) * (height - 1)  # 注意：需要反转 Y 轴
```

**坐标系统对应关系**:
```
等距长方投影 (EXR):              IES Type C:
y=0 (顶部) = Zenith (天顶)   ←→  180° = Zenith
y=height/2 = Horizon (地平线) ←→  90° = Horizon
y=height (底部) = Nadir (天底) ←→  0° = Nadir
```

**映射规则**:
- IES 0° (Nadir/向下) → EXR 底部 (y = height-1)
- IES 90° (Horizon) → EXR 中间 (y = height/2)
- IES 180° (Zenith/向上) → EXR 顶部 (y = 0)

### 已修复的 Bug

1. **V-Shape Bug**: 原代码 `y = (v_angle / 180.0) * height` 导致垂直渐变图生成 V 字形曲线而非线性斜线
2. **Unreal Engine 导入失败**:
   - 改用 LM-63-1995 格式
   - 单位改为 meters (units_type=2)
   - 使用球面积分计算 lumens

## IES 文件格式要求 (Unreal Engine 兼容)

```
IESNA:LM-63-1995                    # 使用 1995 版本更好兼容
[TEST] ...
[MANUFAC] ...
TILT=NONE
1 <lumens> 1.0 37 73 1 2 0.0 0.0 0.0   # units_type=2 (米)
1.00 1.00 100.0
<垂直角度 0-180°>
<水平角度 0-360°>
<candela 值 - 必须有变化，不能全部相同>
```

## 开发命令

### Backend
```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt
python app.py                  # 启动服务器 http://localhost:5000
```

### Frontend
```bash
cd frontend
npm install
npm run dev                    # 启动开发服务器 http://localhost:5173
```

### 测试
```bash
cd backend
venv\Scripts\activate

# 调试坐标映射
python debug_mapping.py

# 生成真实测试 EXR
python generate_test_exr.py

# 测试转换
python test_realistic_conversion.py
```

## API 端点

| 方法 | 路径 | 描述 |
|------|------|------|
| POST | /api/upload | 上传 EXR 并转换 |
| GET | /api/download/{job_id} | 下载 IES 文件 |
| GET | /api/health | 健康检查 |

## 配置参数 (config.py)

- `MAX_FILE_SIZE`: 100MB
- `VERTICAL_RESOLUTION`: 37 (5° 增量, 0-180°)
- `HORIZONTAL_RESOLUTION`: 73 (5° 增量, 0-360°)
- `MAX_CANDELA`: 1000 cd

## 注意事项

1. **测试文件**: `testIES.exr` 是均匀图像，所有 candela 值相同，不适合 UE 导入测试。使用 `generate_test_exr.py` 生成有变化的测试图。

2. **坐标映射**: 修改 `converter.py` 中的坐标映射时，务必使用 `debug_mapping.py` 验证。

3. **IES 验证**: 生成的 IES 文件可用 IES Viewer 或直接导入 Unreal Engine 验证。

4. **Python 编码**: Windows 下打印 Unicode 字符需要 `sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')`

## 文档

- `README.md` - 完整使用说明
- `QUICKSTART.md` - 快速开始指南
- `UNREAL_ENGINE_FIX.md` - UE 兼容性修复详情
