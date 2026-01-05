# RLM-MVS 架构索引

> **⚡ 快速导航**：
> - **系统怎么运转**？→ [系统运转图](#系统运转图)（一次完整执行过程）
> - **改功能代码在哪**？→ [模块映射表](#模块映射表改哪个文件)
> - **为什么这样设计**？→ [架构决策记录](#架构决策记录为什么这样设计)

---

## 系统本质

**RLM-MVS** = 通过本地Python REPL环境模拟递归语言模型(Recursive Language Models)处理超长文本的能力

**核心理念**：
- **环境模式**: 长文本存为Python变量而非直接喂给神经网络
- **符号化操作**: 模型通过写代码(探测/切分/正则)主动操作文本
- **递归突破**: 两层递归调用(Root→Sub→SubSub)突破上下文窗口限制

**验证目标**: 证明通过`llm_query()`封装,AI能获得"无限扩展的虚拟内存"

---

## 系统运转图

### 一次完整执行过程(从PDF到递归汇总答案)

**场景**: 用户输入一本未切分的443页PDF《计算_吴瀚清》和问题,系统通过两层递归生成答案

```
《计算_吴瀚清.pdf》(443页) + 问题("总结全书核心思想")
     ↓
Phase 1: 文本提取
     pdf_to_text()  # src/pdf_extractor.py
          输入: PDF文件路径
          输出: 纯文本字符串(约15-20万字)
     ↓
Phase 2: REPL环境初始化
     initialize_repl_env(context, llm_query)  # src/repl_env.py
          输入: 长文本context + llm_query函数引用
          输出: 注入context变量的执行环境
     ↓
Phase 3: Root LLM规划 (第一层)
     root_llm(system_prompt, question)  # src/rlm_core.py
          │   输入: 含两层递归示例的System Prompt + 用户问题
          │   输出: Python代码(探测context结构,切分策略)
          │
          ├─> 生成代码示例:
          │   ```python
          │   print(context[:500])  # 探测文本结构
          │   chunks = context.split("\n\n第")  # 按章节切分
          │   results = []
          │   for i, chunk in enumerate(chunks[:10]):
          │       res = llm_query(f"总结第{i+1}章:{chunk}")
          │       results.append(res)
          │   ```
          │
          └─> execute_code(generated_code)  # 执行代码
                   ↓ 触发10次 llm_query()
     ↓
Phase 4: Sub LLM处理 (第二层,由Root代码触发)
     llm_query(prompt)  # src/rlm_core.py::llm_query()
          │   输入: "总结第1章:[1.5万字文本]"
          │   判断: len(prompt) > 50k?
          │       ├─ 否 → 直接调用qwen_api_call()
          │       └─ 是 → 返回ERROR,强制再切分
          │
          ├─> Sub LLM发现文本仍超长,生成二次切分代码:
          │   ```python
          │   paragraphs = chunk.split("\n\n")
          │   sub_results = []
          │   for p in paragraphs:
          │       sub_res = llm_query(f"提取关键点:{p}")
          │       sub_results.append(sub_res)
          │   return "\n".join(sub_results)
          │   ```
          │
          └─> 触发30次 SubSub调用
     ↓
Phase 5: SubSub LLM处理 (第三层,由Sub代码触发)
     llm_query("提取关键点:[5000字段落]")
          输入: 小块文本(已满足长度限制)
          输出: 精炼摘要(200-500字)
     ↓
Phase 6: 逐层汇总
     Sub汇总30个SubSub结果 → 返回给Root
     Root汇总10个Sub结果 → 检测到FINAL()钩子
     ↓
FINAL("全书核心思想:...")  # 最终答案输出
```

---

### 数据流动表

| Phase | 模块 | 输入 | 输出 | 核心作用 |
|-------|------|------|------|---------|
| **Phase 1** | `pdf_extractor.py` | PDF文件路径 | 纯文本字符串 | PDF→文本(带OCR) |
| **Phase 2** | `repl_env.py` | 长文本+函数引用 | 执行环境字典 | 注入context变量 |
| **Phase 3** | `rlm_core.py::root_llm()` | System Prompt+问题 | Python代码字符串 | Root规划切分 |
| **Phase 3.1** | `repl_env.py::execute_code()` | Python代码 | 执行结果 | 运行生成的代码 |
| **Phase 4** | `rlm_core.py::llm_query()` | Sub任务prompt | 摘要/ERROR | 递归调用判断 |
| **Phase 5** | `qwen_api_call()` | API请求 | 模型响应 | 调用真实LLM |
| **Phase 6** | FINAL()检测 | 执行日志 | 最终答案 | 提取终止信号 |

---

### 关键数据结构

**REPL执行环境**（注入模型生成代码的运行时）：
```python
{
  "context": str,              # 长文本变量(15-20万字)
  "llm_query": Callable,       # 递归调用函数
  "print": Callable,           # 观察中间状态
  "re": module,                # 正则表达式库
  "__builtins__": dict         # 受限的Python标准库
}
```

**递归调用配置**（控制层级和终止条件）：
```python
{
  "max_depth": 2,              # 最大递归深度(Root→Sub→SubSub)
  "max_chunk_size": 50000,     # 单次调用字符上限(5万字)
  "min_batch_size": 20000,     # 最小批处理大小(2万字)
  "current_depth": 0           # 当前递归深度(动态追踪)
}
```

**执行轨迹记录**（验证两层递归是否发生）：
```python
{
  "call_stack": [              # 调用栈
    {"depth": 0, "action": "Root规划", "chunk_count": 10},
    {"depth": 1, "action": "Sub处理章节1", "chunk_count": 3},
    {"depth": 2, "action": "SubSub处理段落1", "result": "..."}
  ],
  "total_api_calls": 41,       # API调用统计
  "success": True              # 是否成功完成
}
```

---

## 架构分层(还原论视角)

**三大支柱**:
1. **文本提取**: `src/pdf_extractor.py`（OCR+纯文本提取,处理扫描版PDF）
2. **REPL执行**: `src/repl_env.py`（代码沙箱,注入context变量+llm_query函数）
3. **递归调用**: `src/rlm_core.py`（Root/Sub/SubSub三层LLM协作,长度判断+自动终止）

**关键机制**:
- **长度判断触发二次切分**: `llm_query()`内置长度检查,超限返回ERROR倒逼模型再切分
- **FINAL()退出检测**: 正则匹配`FINAL\((.*?)\)`提取最终答案,终止递归
- **代码提取与执行**: 从LLM响应中提取markdown代码块,用`exec()`在隔离环境执行

---

## 模块映射表(改哪个文件)

| 维度 | 模块 | 职责 | 测试 |
|------|------|------|------|
| **Phase 1: 文本提取** | `src/pdf_extractor.py` | PDF→纯文本(OCR+直接提取) | `tests/test_pdf_extract.py` |
| **Phase 2: REPL环境** | `src/repl_env.py` | 代码沙箱+变量注入+执行器 | `tests/test_repl_env.py` |
| **Phase 3: 递归核心** | `src/rlm_core.py` | Root/Sub/SubSub调用逻辑 | `tests/test_rlm_recursive.py` |
| ├─ API封装 | `src/qwen_client.py` | 阿里云qwen-long API调用 | `tests/test_qwen_api.py` |
| ├─ Prompt模板 | `src/prompts/rlm_system.py` | 中文化RLM System Prompt | - |
| **Phase 4: 主流程** | `main_rlm.py` | 端到端执行入口 | `tests/test_e2e.py` |
| **配置** | `config.py` | 递归参数+API配置 | - |

---

## 架构决策记录(为什么这样设计)

| 决策 | ADR文档 | 核心Trade-off |
|------|---------|--------------|
| PDF提取策略 | `ADR/001-pdf-ocr-extraction.md` | 直接提取→快但扫描版失败; OCR→慢但兼容性强 |
| REPL执行方式 | `ADR/002-repl-sandbox.md` | exec()裸执行→简单但不安全; RestrictedPython→安全但复杂 |
| 递归终止条件 | `ADR/003-recursive-termination.md` | 固定深度→可预测但不灵活; 长度判断→灵活但可能爆栈 |

**最新ADR** (2026-01-05):
- **问题**: 如何验证RLM能处理超长文本?传统方法是直接塞给LLM,但会上下文腐烂
- **解决方案**: 搭建本地REPL环境,模型写代码主动切分,两层递归验证
- **效果**: 预期能处理15-20万字文本,API调用约40次,成本<¥10
- **影响范围**: 新建`src/pdf_extractor.py`, `src/repl_env.py`, `src/rlm_core.py`三个核心模块

---

## 项目结构图

```
2507-book-reader/
├── src/
│   ├── pdf_extractor.py       # PDF文本提取(OCR+直接提取)
│   ├── repl_env.py             # REPL代码执行环境
│   ├── rlm_core.py             # 递归LLM调用核心
│   ├── qwen_client.py          # 阿里云API封装
│   ├── prompts/
│   │   └── rlm_system.py       # RLM System Prompt模板
│   └── pdf_splitter.py         # (已有)PDF章节切分工具
├── tests/
│   ├── test_pdf_extract.py     # PDF提取单元测试
│   ├── test_repl_env.py        # REPL环境测试
│   ├── test_rlm_recursive.py   # 递归调用测试
│   └── test_e2e.py             # 端到端集成测试
├── books/
│   ├── 计算_吴瀚清.pdf          # 测试数据(443页,未切分)
│   └── 叙事经济学.pdf           # 备选数据
├── output/
│   └── rlm_traces/             # 执行轨迹日志(调试用)
├── ADR/                        # 架构决策记录
│   ├── 001-pdf-ocr-extraction.md
│   ├── 002-repl-sandbox.md
│   └── 003-recursive-termination.md
├── config.py                   # 全局配置
├── main_rlm.py                 # 主入口
├── ARCHITECTURE.md             # 本文档
├── CLAUDE.md                   # AI协作规范
└── README.md                   # 用户快速上手
```

---

<details>
<summary>🔀 递归调用机制(核心创新)</summary>

### llm_query()函数的双模式

**触发时机**: Root/Sub生成的代码中调用`llm_query(prompt)`

**长度判断逻辑**:
```python
def llm_query(prompt, current_depth=0):
    if len(prompt) < 50000:
        # 直接调用API
        return qwen_api_call(prompt)
    elif current_depth >= 2:
        # 达到最大深度,强制调用(可能失败)
        return qwen_api_call(prompt, force=True)
    else:
        # 返回错误,倒逼模型切分
        return "ERROR: Prompt too long ({}字), please split into smaller chunks".format(len(prompt))
```

**典型场景**:
- **场景1(Sub正常处理)**: Root切分为10个1.5万字chunk → Sub直接调用API
- **场景2(Sub触发二次切分)**: Root切10个,但某章8万字 → Sub收到ERROR → Sub写代码再切3块 → SubSub处理
- **场景3(达最大深度)**: SubSub仍超长 → 强制调用(记录警告)

**实现位置**: `src/rlm_core.py` L45-L67

</details>

---

<details>
<summary>🎯 递归终止条件</summary>

**控制参数**:
- `max_depth`: 2 (Root→Sub→SubSub)
- `max_chunk_size`: 50000字符
- `min_batch_size`: 20000字符(防止碎片化)

**终止条件**:

| 条件 | 终止原因 | 标志 |
|------|---------|------|
| 检测到`FINAL(...)` | Root完成汇总,输出最终答案 | 成功退出 |
| `current_depth >= 2` | 达到最大递归深度 | 强制终止 |
| API调用超过100次 | 成本保护 | 异常退出 |
| 执行超过30分钟 | 超时保护 | 异常退出 |

</details>

---

<details>
<summary>🔌 外部API接口</summary>

### 阿里云qwen-long API

**核心接口**:
- `qwen_api_call(prompt, model="qwen-long")`: 调用LLM生成响应
- `upload_file(file_path)`: (未使用,RLM不依赖文件上传)

**认证配置**:
```python
API_KEY = "sk-0e687ddc..."  # 从src/qwen_long.ipynb迁移
BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
```

**成本估算**:
- qwen-long定价: 约¥0.02/千tokens
- 单次调用平均5万字(约7k tokens) → ¥0.14/次
- 40次调用 → 总成本约¥5.6

**详细文档**: https://help.aliyun.com/zh/model-studio/

</details>

---

**维护承诺**: 架构级别的修改,立即同步本文档,无需询问。详见 [CLAUDE.md](CLAUDE.md) 文档同步规则。
