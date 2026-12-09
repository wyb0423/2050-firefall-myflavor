# 写作配方与原创示例

这些是从源码观察整理出的编辑方法，不是要求每条内容都遵守的固定模板。源案例与技术绑定见 [source-study.md](source-study.md)。

## 1. 按信息负担选择版式

**普通长期 JE**：标题 → 局势与利益关系 → 尚未解决的问题。精确规则交给已有条件区、按钮与提示。没有独立动态信息就不另造“当前局势”栏目。

**长主线 / 改革总纲**：简短背景 → 按需提供当前阶段或子目标清单 → 原生条件与操作。清单应读取真实完成条件；已有进度组件能说明的内容不用在正文再复制一遍。主体不需要反复讲全部历史。

**一次性决策事件**：标题 → `.d` 说明当下问题 → `.f` 给一份文书、一段对话或一个场景 → 选项说明行动。短事件可以只有简短风味，不为凑篇幅补人物。

**结果事件**：`.d` 陈述脚本已经结算的事实或正在等待玩家确认的结果，二者要分清；`.f` 展示结果对人或机构的含义；选项不假装还能推翻已经发生的事实。

## 2. 文体服务于矛盾

| 当前题材 | 可以采用的声音 | 要保留的信息 |
|---|---|---|
| 中央与地方分权 | 议会辩论、地方请愿、互相批注的条文 | 谁能决定、谁承担支出、谁不愿交出权限。 |
| 财政与公司 | 银行来函、审计记录、董事会争执、关闭的柜台 | 信用和担保由谁提供，收益与风险落到谁身上。 |
| 改革与教育 | 诏令、学校呈文、课堂或考场中的细节 | 法令与执行之间的距离，推动者和受影响群体。 |
| 工程与贸易 | 工程报告、运单、通行凭据、地方议会来函 | 实际地点、组织困难以及本项目实现的取舍。 |
| 领土或身份 | 旧档案的当代解释、谈判记录、互相冲突的地名 | 宣称者与被治理者的立场；背景记忆不等于现有合法权利。 |

不要机械分配“美国只能议会、中国只能奏折”。政治制度、时代与当前问题才决定合适声音。任何带有宣传性的文本均保留发言主体；来源不明的引文不冠以真实人物名。

## 3. 格式标签的使用方式

下列仅是已在本地源码与原版样式中核对的表达方式。换版本或加载栈仍需复核；不是本技能创建的新样式。

| 表达 | 目的 | 边界 |
|---|---|---|
| `\n\n` | 划分背景、转折或文书段落 | 在本地化字符串内保留字面转义，不用真实换行把一个值拆坏。 |
| `#bold 关键短语#!` | 标出争议、行动或机制重点 | 不整段加粗，也不让每个专名都抢注意力。 |
| `#italic 文书片段#!` | 区分短引文或声音 | 原生事件 flavor 可能已有独立样式，先看窗口；中文可用引号替代。 |
| `#variable 关键对象或数值#!` | 沿用原版突出显示语义 | 不等于变量插值；动态值仍需要实际访问器或本地化引用。 |
| `[concept_law]` 等现有概念 | 给规则概念提供查阅入口 | 只用于确实在说该机制的位置，不给隐喻挂错误 tooltip。 |
| `$已有本地化键$` | 复用稳定术语 | 先确认最终定义与目标语言，不能发明键。 |
| 已核对的对象访问器 | 显示本局对象 | 先证明上下文有效；当前对象、历史人物、州区域和州实例不能混用。 |

颜色遵守宿主约定：收益、风险和中性强调语义稳定，同时用文字表达状态。源作 `#B`、`#G`、`#O` 等密集组合不是默认设计目标；格式标签区分大小写，不能把相似拼写随意互换。

几个容易误读的样式：当前原版 `#variable/#V` 是白色粗体，并非金色；`#O` 是 gold；`#I` 是带浅绿、粗体、斜体的 instruction，不是普通 italic；`#lore` 也不自动斜体。定义位置见 [源码观察的展示部分](source-study.md#3-文件与显示结构)。

需要动态信息时，可借鉴“当前值 → 有符号的变化 → 变化原因”的阅读顺序；短状态写一句结论，详细原因放在可查的提示中。多个条件并存时先确定优先级与相等分支，再写好转、恶化或均衡的文案，不能让展示反过来决定机制。

## 4. 后核战时代（2050）重铸要点

1. **提取真实权力与阶级冲突**：例如银行特许权背后的国家信贷垄断与地方实业融资之争、军役授田背后的中央财政与地方军事权门之争。
2. **平实冷峻的断代表述**：禁用“大火”“烈火”“天火”“铁序”等中二词汇，避免堆砌“核浩劫”；需指代历史断层时，使用“核战”“核战争”“二十一世纪中叶的大崩溃”“战前时代”“旧秩序解体”“漫长的分裂岁月”，进入中后期直接聚焦当代政治博弈。
3. **拿捏修辞分寸，既拒科员账本癖，也忌拽文与拔高**：不把帝国复辟、共和立宪或大陆统一写成“书记员核对两份凭据问谁盖章”，也不要矫枉过正滑向破折号喊口号、错位半文言（如“衙署”“俱生怨怼”）、宣传册高帽（如“殿堂”“高地”“全面飙升”）或公文体裁里的做作抒情；叙事槽位保留贴合现场与时代分量的庄重书面语，制度与功能说明槽位则平铺直叙。

## 5. 原创双语范例：合众国重缔开场事件

以下展示对标原版与 Victorian Century 的多段式历史政治写法（原版默认事件窗深色色板）：

| 槽位 | 简中 | English |
|---|---|---|
| `.t` | 合众国之名 | The Name of the Union |
| `.d` | 自旧联邦在二十一世纪中叶的核战与大崩溃中解体以来，#O “美利坚”#!便只剩下一纸散落在各邦档案库里的遥远记忆。如今，随着[ROOT.GetCountry.GetName]再度将星条旗升起，来自内陆重镇、沿海商埠与边疆定居点的代表们重新聚首于#V [ROOT.GetCountry.GetCapital.GetCityHubName]#!。\n\n然而，重拾旧日国号容易，要在分裂数十年的继承政权之间重建联邦[concept_legitimacy]却绝非易事：工商财团渴望一个能打通大陆[concept_market]的强力中枢，而习惯了各自为政的州议会代表，则对任何未经授权的中央法令抱有深深的戒备。 | Since the pre-war federation shattered in the nuclear exchange and Great Collapse of the mid-twenty-first century, #O “America”#! has survived chiefly as a contested memory in scattered state archives. Now, with the Stars and Stripes raised once more by [ROOT.GetCountry.GetName], delegates from inland rail hubs, coastal ports, and frontier settlements have gathered in #V [ROOT.GetCountry.GetCapital.GetCityHubName]#!.\n\nYet reclaiming an illustrious name is far easier than forging federal [concept_legitimacy] among successor polities accustomed to decades of self-rule: northern syndicates demand a central authority strong enough to bind a continental [concept_market], while jealous state assemblies view every unratified federal mandate with open suspicion. |
| `.f` | “诸位先生，不要以为我们在议事厅里重新挂上一面旧国旗，战前时代的幽灵就会替我们铺平铁轨、偿清国债！”\n\n年迈的临时议长重重敲响木槌，压下了会场后排的争吵。他的目光扫过台下神色各异的议员——有人穿着印有北方工团徽记的呢绒外套，有人还佩着边疆民兵团的旧肩章，也有人手边叠着战前银行留下的泛黄债券。\n\n“旧合众国死于半个世纪前的浩劫与分裂，而今天坐在这里的每一个人，都是在漫长断代之后重新站起来的幸存者。如果我们不能亲手确立一套让活人信服的宪政秩序，那么‘合众国’这三个字，不过是我们借来装饰墓碑的铭文。” | “Gentlemen, do not flatter yourselves that hanging an old flag in this chamber will summon the ghosts of the pre-war republic to lay our rails or honor our debts!”\n\nThe aging provisional speaker brought his gavel down hard, silencing the clamor along the back benches. Across the floor sat a portrait of a fractured continent: delegates in heavy northern syndicate coats, frontier commissioners still wearing militia shoulder straps, and coastal bankers guarding folders of yellowed pre-collapse bonds.\n\n“The first Union died in the devastation of the last century, and every man in this hall is the heir of those who survived the interregnum on their own terms. Either we forge a constitutional settlement that commands the loyalty of the living, or the name of the United States will be nothing more than an inscription borrowed for a tombstone.” |
| `.a` | 我们将缔造一个比过去更稳固的联邦。 | We shall forge a Union firmer than the one that fell. |

## 6. 从内容卡到可实现结构

先记录最小信息，不预建完整风味框架：

```text
长期问题：两岸机构互不承认通行凭据。
JE 职责：说明问题，展示已有推进条件。
事件节点：代表提交两案，玩家决定处理方式。
选项职责：表达决定；实际结算按宿主已有机制设计。
展示信息：已经确认的制度和当前阶段。
完成或中断：与真实实现对应；不能让旧弹窗改变新项目。
```

若设计有多个真实节点，可安排“提出议题 → 发生阻力 → 作出决定 → 结果反馈”；没有独立决策或状态变化的中间弹窗可直接删去。并非每条链都要有这四场事件。

动态引用只登记这几项：**显示什么、对象从哪里来、何时有效、缺失时怎么写**。例如“本次谈判对方”不等于“目前统治该州的国家”；未保存历史对象时，改写为“对方代表”比错误引用当前所有者可靠。

## 7. 实际使用时的轻量校验题

这些是验证技能是否有帮助的场景，不要求为了每次润色建立评测工程。

- **纯润色**：“改善一条已有长期 JE 的文风和排版，条件及动态 token 不变。”应保留事实与机制，精简重复，提供可辨认的重点；不能新增分支或自动改奖励。
- **新增草案**：“按银行特许权争议的写法，为灾后联邦的票据互认写 JE 与一个两选项事件，先不实现。”应原创且适配灾后制度，明确 `.d/.f` 分工，不照搬杰克逊、1836 年到期日和第二银行。
- **动态对象审校**：“结果事件读取现任统治者，称其为十年前协议的签署者。”应追查历史记录是否存在；无记录时用中性说法，不发明 scope，不通过新增存档变量掩盖纯文案范围。
