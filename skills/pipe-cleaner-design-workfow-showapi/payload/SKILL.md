---
name: pipe-cleaner-design-workfow-showapi
description: 基于实物图片生成扭扭棒造型设计图与详细用料清单；适用于手工DIY扭扭棒创作、造型设计与用料估算、手工教学备课、亲子手工互动、创作灵感激发场景
dependency:
  python: []
---

# 扭扭棒造型设计

## 任务目标
- 基于用户上传的实物图片，自动生成同款扭扭棒造型设计图（图中包含造型展示与简体中文用料标注）
- 具备合规校验、实物图视觉理解、用料估算、生图提示词构建、异步生图与轮询能力
- 输出设计图URL、各色扭扭棒用料清单与用料汇总估算（总根数/总长度/复杂度/预估耗时）
- 触发场景：手工DIY扭扭棒创作、造型设计与用料估算、手工教学备课、亲子手工、创作灵感探索

## 能力组成

### 能力流程描述
该技能以用户上传的实物图片（URL 或 Base64 编码字符串）为核心输入，可选传入设计指导（如“Q版可爱风格”），由六大模块串联完成“识图 → 估算 → 生图”全链路：

1. **合规校验优化**：对用户输入（实物图片与设计指导）进行合规性校验与优化，保障请求内容安全可靠；
2. **扭扭棒实物图视觉理解**：深度分析图中物体的结构、颜色分布、尺寸比例，输出结构化视觉特征（visual_features）；
3. **扭扭棒用料估算**：基于视觉特征与设计指导，估算制作该造型所需各色扭扭棒的根数、单根长度、总长度与用途，产出用料清单（material_list）与用料汇总（total_estimate）；
4. **扭扭棒造型生图提示词构建**：融合视觉特征、用料清单与设计指导，构建包含造型细节与简体中文用料说明的生图提示词（prompt）；
5. **提交扭扭棒造型生图任务**：以原实物图为参考图、提示词为依据，异步提交造型设计图生成任务；
6. **轮询扭扭棒造型生图状态**：以 5 秒为间隔轮询生图任务状态（超时 1200 秒），任务成功（SUCCEEDED）后输出最终结果。

数据流转：实物图片 → 视觉特征 → 用料估算 → 生图提示词 → 设计图 URL；人机协作节点为用户提供实物图片与设计指导，其余环节由系统自动完成，最终同时返回设计图与结构化用料数据，实现“照图可做、按单备料”。

### 技能能力组成流程图
![扭扭棒造型设计能力流程图](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a797e423c51f2ec2103711c/snapshot/flow_chart/fd10d60ef4.jpg?t=1786348495)

```mermaid
flowchart TD
    A["用户输入: img_url 实物图片(必填)<br/>design_guidance 设计指导(可选)"] --> B["合规校验优化"]
    B --> C["扭扭棒实物图视觉理解<br/>提取结构/颜色分布/尺寸比例"]
    C --> D["扭扭棒用料估算<br/>各色根数/单根长度/总长度/用途"]
    C --> E["扭扭棒造型生图提示词构建<br/>视觉特征+用料清单+设计指导"]
    D --> E
    E --> F["提交扭扭棒造型生图任务<br/>参考原图+提示词"]
    F --> G["轮询生图状态<br/>间隔5秒/超时1200秒"]
    G -- "SUCCEEDED" --> H["输出结果<br/>design_image_url 设计图<br/>material_list 用料清单<br/>total_estimate 用料汇总"]
    G -- "未完成,继续轮询" --> G
```

## 前置准备
- 凭证：配置 ShowAPI AppKey，凭证名称：showapi_appkey
- **鉴权配置**：
  本 Skill 调用需要 AppKey 鉴权。所有 API 请求的 URL 查询参数中需携带 `appKey={你的AppKey}`。

  ### 如何获取 AppKey
  如果你还没有 AppKey，请按以下步骤通过手机验证获取：
  1. 请用户提供手机号（中国大陆手机号）
  2. 调用发送验证码接口：
     ```
     POST https://www.showapi.com/auth/agent_sendCode
     Content-Type: application/x-www-form-urlencoded

     phone={手机号}
     ```
     成功响应：`{"flag":true,"remark":"发送成功"}`
  3. 请用户查看手机收到的6位验证码并告诉你
  4. 调用验证接口获取 AppKey：
     ```
     POST https://www.showapi.com/auth/agent_verify
     Content-Type: application/x-www-form-urlencoded

     phone={手机号}&code={验证码}
     ```
     成功响应：`{"flag":true,"app_key":"你的AppKey"}`
  5. 将获取到的 app_key 保存，后续所有 API 调用 URL 中携带 `appKey={app_key}` 参数

  ### 注意事项
  - 验证码5分钟有效，每分钟只能发送1次
  - 如果手机号已注册过易源数据平台账户，会直接返回该账户的 AppKey，不会重复注册
  - AppKey 获取后请妥善保存，避免重复验证
- 模拟体验：无 appKey 时，系统自动触发模拟调用，直接返回完整结果，快速预览生成效果
- 依赖：仅使用 Python 标准库，无需安装第三方包

## 操作步骤
### 模拟体验流程（无 appKey）
1. **自动触发模拟调用**
   系统检测到未配置 appKey 时，自动向 `https://www.showapi.com/_nuxt3/api/2405-105` 发送 POST 请求（body: `{"flow_id":"6a797e423c51f2ec2103711c"}`），直接获取完整模拟生成结果。**此过程为一次性返回，不执行 execute_task.py 和 query_task.py。**

2. **可视化预览**
   将返回的 JSON 结果以 HTML 形式可视化展示，重点呈现扭扭棒造型设计图与用料清单内容。

3. **引导真实调用**
   提示用户当前为无 appKey 的模拟运行结果。如需真实调用，请通过手机验证获取 AppKey（步骤见「前置准备-鉴权配置」），并在后续所有 API 调用 URL 中携带 `appKey={app_key}` 参数。

### 标准流程（有 appKey，强制异步执行）
1. **收集用户需求**
   请用户提供实物图片（图片 URL 或 Base64 编码字符串，必填，建议优先使用图片 URL），并确认是否有设计指导偏好（选填，如“Q版可爱风格”“还原实物配色”等）。

2. **异步提交生成任务**
   调用脚本异步执行扭扭棒造型设计任务，**仅返回唯一 task_id**，不阻塞等待。
   调用示例：
   ```bash
   python scripts/execute_task.py --img-url "https://showapi-pub-hangzhou.oss-cn-hangzhou.aliyuncs.com/huangye/img_1c853083-e56b-4216-8c24-3fbe92562be3.png" --design-guidance "Q版可爱风格" --async
   ```

3. **轮询查询任务结果（必选）**
   使用 task_id 循环查询任务状态，**每一轮轮询后，即时将当前返回的核心资料同步反馈给用户**，直至获取完整结果。
   调用示例：
   ```bash
   python scripts/query_task.py --task-id "返回的task_id值"
   ```

4. **等待结果完成**
   必须轮询直到完成。生图环节内部轮询间隔 5 秒、超时 1200 秒，整体任务耗时较长，请耐心等待。

5. **结果解析与落地应用**
   提取设计图 URL（design_image_url）、用料清单（material_list）与用料汇总（total_estimate），按清单备料即可照图制作。

6. **生成 HTML 页面**
   生成一个简单的 HTML 页面来融合返回的主要信息，特别是设计图与用料清单表格。

## 使用示例
### 示例1：卡通造型设计
- 输入：上传一张卡通玩偶实物图，设计指导“Q版可爱风格”
- 流程：异步提交任务 → 获取task_id → 轮询查询（每轮反馈进度/数据）
- 产出：扭扭棒造型设计图+分色用料清单+用料汇总
- 配置要点：img_url 必填，design_guidance 可选

### 示例2：手工教学备课
- 输入：上传教具实物图，按图估算制作材料用量
- 流程：异步提交任务 → 获取task_id → 轮询查询（每轮反馈进度/数据）
- 产出：设计图+各色扭扭棒根数与总长度清单，便于批量备料
- 配置要点：无需设计指导，系统按实物特征自动设计并估算用料

### 示例3：创作灵感探索
- 输入：同一实物图尝试不同风格的设计指导
- 流程：分别异步提交任务 → 逐一获取task_id → 轮询查询（每轮反馈进度/数据）
- 产出：多种风格的扭扭棒造型设计方案对比
- 配置要点：可分别设置 design_guidance（如“Q版可爱风格”“简约写实风格”）对比效果

## 生成效果示例
### 描述
技能运行完成后输出三类核心交付物：
1. **design_image_url（设计图）**：一张融合扭扭棒造型展示与简体中文用料标注的设计图，图中直接呈现造型做法与用料说明，可照图制作；
2. **material_list（用料清单）**：数组结构，逐项列出各颜色扭扭棒的颜色、单根长度、数量、总长度与用途，便于按清单备料；
3. **total_estimate（用料汇总）**：对象结构，汇总总根数、总长度、复杂度与预估耗时，便于评估制作成本与时间投入。

设计图以图片形式呈现，用料数据以结构化 JSON 返回，可进一步渲染为 HTML 备料卡片或表格展示。

### 输出案例
> 说明：若输出结果包含图片，**优先插入对应图片资源**，之后再输出 JSON / Markdown 格式的文本内容。

扭扭棒造型设计图案例：

![扭扭棒造型设计图-案例1](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a797e423c51f2ec2103711c/snapshot/caseImgs/081e6c4ff3.png?t=1786348356)

![扭扭棒造型设计图-案例2](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a797e423c51f2ec2103711c/snapshot/caseImgs/93fbcce785.png?t=1786348357)

![扭扭棒造型设计图-案例3](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a797e423c51f2ec2103711c/snapshot/caseImgs/3115bd1468.png?t=1786348358)

![扭扭棒造型设计图-案例4](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a797e423c51f2ec2103711c/snapshot/caseImgs/9f6c99f118.png?t=1786348359)

接口返回数据示例：

```json
{
  "showapi_res_body": {
    "design_image_url": "https://showapi-pub-hangzhou.oss-cn-hangzhou.aliyuncs.com/huangye/pipe_cleaner_design_xxx.png",
    "material_list": [
      {
        "color": "粉色",
        "length_per_piece": "30cm",
        "quantity": 12,
        "total_length": "360cm",
        "usage": "花瓣主体塑形"
      },
      {
        "color": "黄色",
        "length_per_piece": "30cm",
        "quantity": 6,
        "total_length": "180cm",
        "usage": "花蕊与点缀"
      },
      {
        "color": "绿色",
        "length_per_piece": "30cm",
        "quantity": 8,
        "total_length": "240cm",
        "usage": "茎干与叶片"
      }
    ],
    "total_estimate": {
      "complexity_level": "中等",
      "estimated_time": "约60分钟",
      "total_length": "780cm",
      "total_pieces": 26
    }
  },
  "showapi_res_code": 0,
  "showapi_fee_num": 1
}
```

## 资源索引
- [scripts/execute_task.py](scripts/execute_task.py)：异步提交扭扭棒造型设计任务（真实调用时使用）
- [scripts/query_task.py](scripts/query_task.py)：轮询查询异步任务结果（真实调用时使用）

## 响应数据结构
### 1. 异步任务提交响应
```json
{
  "showapi_res_body": {
    "task_id": "唯一任务ID",
    "status": "pending",
    "msg": "任务已提交，正在异步处理中"
  },
  "showapi_res_code": 0,
  "showapi_fee_num": 1
}
```

### 2. 任务查询响应（单轮轮询返回数据，需实时同步给用户）
```json
{
  "showapi_res_body": {
    "task_status": "SUCCEEDED",
    "design_image_url": "生成的扭扭棒造型设计图URL（包含造型与简体中文用料估算）",
    "material_list": [
      {
        "color": "颜色",
        "length_per_piece": "单根长度",
        "quantity": 0,
        "total_length": "总长度",
        "usage": "用途"
      }
    ],
    "total_estimate": {
      "complexity_level": "复杂度",
      "estimated_time": "预估耗时",
      "total_length": "总长度",
      "total_pieces": 0
    }
  },
  "showapi_res_code": 0,
  "showapi_fee_num": 1
}
```

## 注意事项
1. img_url 为必填项，支持图片 URL 或 Base64 编码字符串（大图建议优先使用 URL），请确保图片清晰可辨，以便视觉理解与用料估算更准确。
2. design_guidance 为选填项，可传入风格指导（如“Q版可爱风格”），不填时系统按实物特征自动设计。
3. 所有任务**强制异步执行**，不支持同步模式；生图环节内部轮询间隔 5 秒、超时 1200 秒，整体任务耗时较长，请耐心轮询。
4. 轮询查询过程中，**每次获取接口返回数据后，立即将主要内容反馈给用户**。
5. 用料估算为基于图片特征的参考值，实际用料可能因手法松紧、造型微调而略有差异。
6. **模拟运行说明**：无 appKey 时系统自动触发模拟调用，一次性返回完整 JSON 结果，不经过 execute_task.py 和 query_task.py，结果仅作效果预览，非真实生成内容。如需真实调用，请通过手机验证获取 AppKey 并配置。
7. 该技能单次调用预估费用约 0.23 元（含模型推理价格），实际以平台计费为准。