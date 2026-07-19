# Dataset Doppler

Dataset Doppler 用时间化视图比较本地 CSV/Parquet 数据集版本，检测 schema、缺失率、唯一值、类别分布和数值分布的变化，并导出无需服务器即可打开的 HTML 报告。当前状态：**v0.1.0**。

```bash
python -m pip install -e '.[dev]'
python scripts/generate_sample_data.py
python scripts/demo.py
```

核心价值：离线处理、可解释 PSI/JS 指标、可分享的静态报告。命令行、Streamlit 页面和示例均连接同一真实领域核心；不会保存原始行数据。含 `token`、`password`、`api_key` 等名称的列会在 profile 中掩码类别值。

```bash
dataset-doppler profile examples/data/customer_v1.csv --version v1 --output reports/v1.json
dataset-doppler profile examples/data/customer_v2.csv --version v2 --output reports/v2.json
dataset-doppler compare reports/v1.json reports/v2.json --json reports/drift.json --html reports/drift.html
```

`customer_v1 → customer_v2` 的合成样例真实包含新增/删除/类型变化，以及类别、数值、缺失率漂移。项目不是数据目录、实时监控或数据契约系统。架构和完整安全边界见英文 [README](README.md) 与 `docs/`。
