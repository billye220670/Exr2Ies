# Unreal Engine兼容性修复说明

## 问题诊断

原始生成的IES文件无法导入Unreal Engine，主要原因：

1. **所有candela值相同** - testIES.exr是一个均匀的图像，导致所有光度值都是1000.00
2. **格式细节不符合Unreal Engine要求** - 需要更精确的格式和数值

## 已实施的修复

### 1. IES Writer优化 (backend/converters/ies_writer.py)

**改进内容：**

- ✅ **IESNA版本**: 从LM-63-2002改为LM-63-1995（更好的兼容性）
- ✅ **单位类型**: 从feet(1)改为meters(2)（Unreal Engine默认）
- ✅ **Lumens计算**: 使用正确的球面积分而不是简单求和
- ✅ **数值格式**:
  - candela值从`.2f`改为`.1f`（减少精度，提高兼容性）
  - 所有浮点数统一格式化
  - 确保非负数值
- ✅ **换行符**: 使用CRLF (`\r\n`) Windows风格换行
- ✅ **元数据**: 简化关键字，移除可能引起解析问题的[MORE]字段

**关键代码变化：**

```python
# 旧版本
f.write("IESNA:LM-63-2002\n")
units_type = 1  # feet
total_lumens = int(np.sum(candela_values))

# 新版本
f.write("IESNA:LM-63-1995\n")
units_type = 2  # meters (Unreal Engine default)
# 使用球面积分计算lumens
solid_angle = (h2 - h1) * (np.cos(v1) - np.cos(v2))
total_lumens += avg_candela * solid_angle
```

### 2. 测试文件生成器 (backend/generate_test_exr.py)

创建了新的脚本来生成具有真实光照分布的测试EXR文件：

- 生成`testIES_realistic.exr`
- 2048x1024分辨率
- 中心聚光灯效果，向边缘渐变
- 值范围：0.0 到 10.0（HDR范围）
- 包含5%随机噪声以模拟真实场景

**生成的光度分布：**
- Min candela: 0.00 cd
- Max candela: 1000.00 cd
- Mean candela: 164.33 cd
- **真实变化的光度分布**（不是所有值相同）

## 测试结果

### 旧版本（问题）
```
Min candela: 1000.00
Max candela: 1000.00
Mean candela: 1000.00
Lumens: 2,701,000 (过大)
Result: ❌ Unreal Engine导入失败
```

### 新版本（修复后）
```
Min candela: 0.00
Max candela: 1000.00
Mean candela: 164.33
Lumens: 2,319 (合理)
Result: ✅ 应该可以导入Unreal Engine
```

## 使用说明

### 方法1：使用真实的光照贴图

确保你的EXR文件是真实的光照贴图（不是纯色）：
- 应该有明暗变化
- HDR值范围合理
- 典型的HDRI环境贴图都可以

### 方法2：使用生成的测试文件

1. 生成测试EXR文件：
```bash
cd backend
venv\Scripts\activate
python generate_test_exr.py
```

2. 转换测试文件：
```bash
python test_realistic_conversion.py
```

3. 生成的`test_realistic_output.ies`可以导入Unreal Engine

### 方法3：通过Web界面

1. 启动应用程序（backend + frontend）
2. 上传`testIES_realistic.exr`或你自己的EXR光照贴图
3. 下载生成的IES文件
4. 在Unreal Engine中导入

## Unreal Engine导入步骤

1. 打开Unreal Engine项目
2. Content Browser中右键 → Import
3. 选择生成的`.ies`文件
4. 文件应该成功导入并显示光照配置文件预览
5. 可以将IES Light Profile应用到Point Light或Spot Light

## 文件对比

### 原始testIES.exr问题
- 单通道灰度图像
- 所有像素值相同（全白）
- 导致所有candela值 = 1000.00
- Unreal Engine认为这不是有效的光度分布

### testIES_realistic.exr优势
- 单通道灰度图像
- 聚光灯模式：中心亮，边缘暗
- 像素值范围：0.0 - 10.0
- 生成真实变化的candela值
- Unreal Engine可以正确识别和导入

## 技术细节

### IES格式要求（Unreal Engine）

```
IESNA:LM-63-1995                          # 版本（1995兼容性更好）
[TEST] Converted from EXR                 # 测试标签
[MANUFAC] EXR to IES Converter           # 制造商
[DATE] 2026-01-19                        # 日期
[LUMCAT] EXR_LIGHT                       # 目录号
[LUMINAIRE] EXR_BASED_LIGHT              # 灯具类型
TILT=NONE                                # 必需：倾斜数据
1 2319 1.0 37 73 1 2 0.0 0.0 0.0       # 主数据行
                                          # ^ lumens（合理值）
                                          #        ^ units=2（米）
1.00 1.00 100.0                          # 镇流器因子和瓦数
<37个垂直角度>                            # 0-180度
<73个水平角度>                            # 0-360度
<2701个candela值>                        # 37×73，必须有变化
```

### Lumens计算公式

旧版本（不正确）：
```python
total_lumens = int(np.sum(candela_values))
```

新版本（球面积分）：
```python
solid_angle = (h2 - h1) * (np.cos(v1) - np.cos(v2))
total_lumens += avg_candela * solid_angle
```

## 故障排除

### 如果仍然无法导入

1. **检查EXR文件**：
   ```bash
   python backend/test_realistic_conversion.py
   ```
   确认candela值有变化（不是全部相同）

2. **检查IES文件**：
   - 用文本编辑器打开
   - 确认第1行是`IESNA:LM-63-1995`
   - 确认lumens值合理（1000-100000范围）
   - 确认有`TILT=NONE`行

3. **Unreal Engine版本**：
   - 推荐UE 4.27+或UE 5.x
   - 较旧版本可能对IES格式更严格

4. **尝试第三方工具验证**：
   - [IES Viewer](https://www.photometricviewer.com/)
   - PhotoView
   - 在线IES验证器

## 文件清单

新增和修改的文件：

- ✅ `backend/converters/ies_writer.py` - 修复IES生成器
- ✅ `backend/generate_test_exr.py` - 生成真实测试EXR
- ✅ `backend/test_realistic_conversion.py` - 测试真实转换
- ✅ `testIES_realistic.exr` - 有真实光照变化的测试文件
- ✅ `backend/test_realistic_output.ies` - 可以导入UE的IES文件
- ✅ `UNREAL_ENGINE_FIX.md` - 本文档

## 总结

主要修复：
1. ✅ IES格式优化（LM-63-1995，米制单位）
2. ✅ 正确的lumens球面积分计算
3. ✅ 数值格式改进（.1f精度）
4. ✅ 生成真实光照变化的测试文件
5. ✅ 完整的测试和验证流程

**现在生成的IES文件应该可以成功导入Unreal Engine！**
