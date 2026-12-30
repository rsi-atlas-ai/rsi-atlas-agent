# 第一视角视频能否看出手指在加力还是卸力？

**研究预实验 v0.1 | 2026-12-30 | 单机 CPU**

固定在同一块触板上，用食指按压。当手指已经接触表面，按时间顺序观察运动是否比看当前帧或看一组打乱的历史帧更能估准当前的力？这个预实验提供数据读取、5 个轻量对照、评分和合成数据测试。

本目录用于独立研究，尚未完成 RSI-Atlas 正式校准。测试覆盖合成 Parquet 样本和本地计算，真实数据下载与模型效果还未验证。候选假设、指标及对照见[研究设计](protocol.md)。

## 快速运行

参考环境为 Python 3.12。在线下载需要能访问 Hugging Face，遵循 [数据使用条件](https://huggingface.co/datasets/eth-siplab/EgoPressure)。数据为 CC BY-NC-SA 4.0，按非商业研究用途开展。脚本不请求 MANO 注释。仓库不包含实验数据。

```bash
git clone --single-branch --branch research/ego-contact-force https://github.com/shirou10086/rsi-atlas-agent.git
cd rsi-atlas-agent/experiments/ego_contact_force
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v test_pilot
```

**第一步，核对一个人。** 仅下载头戴 RGB 和原始传感器分片，6 段视频共 12 个 Parquet 文件。首次下载记录数据集提交版本到 local_data/pilot_revision.txt。重复下载沿用同一提交，其他机器可用 --revision 指定同一版本。

```bash
python pilot.py fetch --preset smoke
python pilot.py run --preset smoke
```

先看 local_results/smoke_dev/audit.csv。检查 usable 数量、各序列的 max_N、悬停段 active 是否异乎寻常、同一人的 high 和 low 是否符合操作预期。异常时回查原始网格和对齐，避免按文件名替代真实力。若已有官方本地目录，跳过 fetch 并传 --root /path/to/egopressure_data，路径下应有 data/p_001/… 。

**第二步，跑一次端到端检查。** 取 4 人，前三人训练，第四人验证。仅检查可行性。

```bash
python pilot.py fetch --preset mini
python pilot.py run --preset mini
```

**第三步，扩到 21 人。** 完整食指子集请求 126 段的 252 个分片。先看一个人下载的实际大小再安排磁盘空间。训练和验证与 mini 的角色划分不同，测试人员从未出现在 mini 中。

```bash
python pilot.py fetch --preset full
python pilot.py run --preset full --split dev
```

只在验证集调整超参数。下面展示接触阈值的敏感性检查。正式测试前记录数据提交版本、代码和最终参数，预先决定如何处理异常。

```bash
python pilot.py run --preset full --split dev --contact 0.1 --out local_results/dev_01
python pilot.py run --preset full --split dev --contact 0.5 --out local_results/dev_05
python pilot.py run --preset full --split dev --seed 2026 --out local_results/dev_shuffle_2026
python pilot.py run --preset full --split test
```

脚本不会覆盖已有结果。重复运行时用 --out 指定新目录。与默认值不同的参数需在最终测试命令中显式传入。开发流程中请勿将 local_data、local_results、缓存或下载凭证加入公开仓库。

## 结果怎么读

| 文件 | 内容 |
|---|---|
| audit.csv | 每段的 RGB 数、传感器行数、有效对齐数、有效窗口数、接触帧数和最大力 |
| summary.json | 运行参数、提交版本、各模型按受试者等权的平均分与支持人数 |
| subjects.csv | 每人每模型的分数和有效样本数，优先查看有多少人受益 |
| diagnostics.csv | 每个人、每只手、每种操作的绝对误差和计数，供本地排错 |
| pairs.csv | 同人同手两个按压序列的实测中位数高低与预测结果，无合格配对则不生成 |

smoke 只生成审计表和摘要。主指标为 sustained_mae_N，越小越好。方向平衡准确率 direction_bal_acc 越高越好。先核对 counts 和 subjects_with_support，缺乏有效数据的分数记空，不能补成零。对于稀疏的持续接触阶段，优先披露样本不足。

## 代码范围

- pilot.py 使用头戴相机 d 的 JPEG 和 pressure.parquet 的 force 字段。按 frame 连接，用连续帧构建历史。训练阶段只读训练角色的标签用于拟合。运行在本机同一进程中，未实现安全隔离。
- test_pilot.py 只在临时目录生成合成的 RGB 与传感器网格，验证单位换算、错序、缺失、断帧、时间方向、受试者切分和计分。合成样本数值不能用作研究结果。
- 研究正式发布前须将数据准备、模型工作区和独立评测隔离。原始文件名会泄露轻重条件，公开数据也可能被检索。请按 [RSI-Atlas 贡献页](https://rsi-atlas.ai/contribute/) 与领域评审确认保密测试协议、授权与交接方式。
