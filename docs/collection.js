'use strict';
const publicExamples=[
  {
    "lane": "contest",
    "title": "乡村文旅活化计划",
    "scene": "在地文旅",
    "lead": "把游客从村口引到老作坊，让路线、体验和回访记录对应起来。",
    "pages": [
      {
        "name": "sample-cover01.jpg",
        "url": "sample-cover01.jpg",
        "label": "封面",
        "copy": "把游客从村口引到老作坊，让路线、体验和回访记录对应起来。"
      },
      {
        "name": "sample-case01.jpg",
        "url": "sample-case01.jpg",
        "label": "方案",
        "copy": "村口识路｜看导览牌，选步行路线；作坊体验｜预约时段，完成一件手作；老街留客｜连接茶铺与返程接驳。沿途记录到访、体验与停留时长。"
      },
      {
        "name": "sample-detail01.jpg",
        "url": "sample-detail01.jpg",
        "label": "详解",
        "copy": "老作坊的一次体验如何排班。把预约、制茶体验和余料盘点放在同一条动线上。"
      }
    ],
    "pptx": "decks/01.pptx",
    "bytes": 10371561
  },
  {
    "lane": "research",
    "title": "低轨卫星地表变化监测研究",
    "scene": "遥感研究",
    "lead": "从多时相影像中区分真实地表变化与云影、季节造成的差异。",
    "pages": [
      {
        "name": "sample-cover02.jpg",
        "url": "sample-cover02.jpg",
        "label": "封面",
        "copy": "从多时相影像中区分真实地表变化与云影、季节造成的差异。"
      },
      {
        "name": "sample-case02.jpg",
        "url": "sample-case02.jpg",
        "label": "方案",
        "copy": "选择同季影像，排除物候差异；配准道路交点，检查地物偏移；掩膜云层和阴影，标注疑似变化区；回查高分影像与地面记录。图中影像为示意，无实测变化率。"
      },
      {
        "name": "sample-detail02.jpg",
        "url": "sample-detail02.jpg",
        "label": "详解",
        "copy": "河岸变了，还是水位变了？对照同一桥头和岸线的拍摄记录。"
      }
    ],
    "pptx": "decks/02.pptx",
    "bytes": 8166136
  },
  {
    "lane": "design",
    "title": "东方花器",
    "scene": "器物设计",
    "lead": "从一枝银杏的插放角度，看瓶口、肩线和底足怎样改变视觉重心。",
    "pages": [
      {
        "name": "sample-cover03.jpg",
        "url": "sample-cover03.jpg",
        "label": "封面",
        "copy": "从一枝银杏的插放角度，看瓶口、肩线和底足怎样改变视觉重心。"
      },
      {
        "name": "sample-case03.jpg",
        "url": "sample-case03.jpg",
        "label": "方案",
        "copy": "副标题 现代设计探索。窄口｜收拢枝条，留出斜插角度；缓肩｜让折光顺着弧面向下；宽足｜支撑偏向一侧的枝叶。正视、俯视、口沿剖面。"
      },
      {
        "name": "sample-detail03.jpg",
        "url": "sample-detail03.jpg",
        "label": "详解",
        "copy": "一枝银杏的三个姿态。细口直插，敞口斜插，宽腹低插。"
      }
    ],
    "pptx": "decks/03.pptx",
    "bytes": 6808699
  },
  {
    "lane": "contest",
    "title": "丘陵梯田生态修复",
    "scene": "生态治理",
    "lead": "顺着雨水走向，定位田埂缺口和坡脚冲刷，安排雨后复查。",
    "pages": [
      {
        "name": "sample-cover04.jpg",
        "url": "sample-cover04.jpg",
        "label": "封面",
        "copy": "顺着雨水走向，定位田埂缺口和坡脚冲刷，安排雨后复查。"
      },
      {
        "name": "sample-case04.jpg",
        "url": "sample-case04.jpg",
        "label": "方案",
        "copy": "先看坡面汇水，再查田埂缺口。坡上截流｜分散来水；田埂护坡｜补齐裸露植被；坡脚排水｜保留通畅出口。雨前定点拍照，雨后复核冲刷痕迹。"
      },
      {
        "name": "sample-detail04.jpg",
        "url": "sample-detail04.jpg",
        "label": "详解",
        "copy": "雨后沿着水痕复查。对照同机位影像，记录冲沟和缺口变化。"
      }
    ],
    "pptx": "decks/04.pptx",
    "bytes": 10023387
  },
  {
    "lane": "research",
    "title": "近海生态观测研究",
    "scene": "海洋科学",
    "lead": "把不同水层的温度、盐度与采样时刻放在同一张断面记录里。",
    "pages": [
      {
        "name": "sample-cover05.jpg",
        "url": "sample-cover05.jpg",
        "label": "封面",
        "copy": "把不同水层的温度、盐度与采样时刻放在同一张断面记录里。"
      },
      {
        "name": "sample-case05.jpg",
        "url": "sample-case05.jpg",
        "label": "方案",
        "copy": "岸边、湾口、外海设站；统一深度基准与时钟；分层记录温度 ℃、盐度和水深 m；对照潮位与天气后再解释差异。曲线均为方法示意。"
      },
      {
        "name": "sample-detail05.jpg",
        "url": "sample-detail05.jpg",
        "label": "详解",
        "copy": "同一站位，怎样复核异常读数？核对探头、时钟和重复测量记录。"
      }
    ],
    "pptx": "decks/05.pptx",
    "bytes": 7613503
  },
  {
    "lane": "contest",
    "title": "乡村振兴的创新与实践",
    "scene": "社会实践",
    "lead": "以合作社的一张订单为线索，拆解收货、分级、结算的责任。",
    "pages": [
      {
        "name": "sample-cover06.jpg",
        "url": "sample-cover06.jpg",
        "label": "封面",
        "copy": "以合作社的一张订单为线索，拆解收货、分级、结算的责任。"
      },
      {
        "name": "sample-case06.jpg",
        "url": "sample-case06.jpg",
        "label": "方案",
        "copy": "副题 茶叶订单如何追到农户。收货核批次｜地块、日期、重量；合作社分级｜等级与复核人；按单结算｜单价、扣项和到账凭证。验收时用同一批次号串联三份记录。"
      },
      {
        "name": "sample-detail06.jpg",
        "url": "sample-detail06.jpg",
        "label": "详解",
        "copy": "一批茶叶如何核对结算？对照称量记录、样盘和结算单。"
      }
    ],
    "pptx": "decks/06.pptx",
    "bytes": 8819141
  },
  {
    "lane": "research",
    "title": "多模态机器学习在蛋白质结构预测中的应用",
    "scene": "学术交流",
    "lead": "展示怎样检查序列信息与结构表示的对应关系，区分预测和实验。",
    "pages": [
      {
        "name": "sample-cover07.jpg",
        "url": "sample-cover07.jpg",
        "label": "封面",
        "copy": "展示怎样检查序列信息与结构表示的对应关系，区分预测和实验。"
      },
      {
        "name": "sample-case07.jpg",
        "url": "sample-case07.jpg",
        "label": "方案",
        "copy": "偏概念性的学术汇报，无实验步骤。序列表示｜描述氨基酸排列；结构表示｜描述空间邻近关系；结果解读｜低置信度区域单独标明。预测模型与实验结构分开展示，示意不代表实测。"
      },
      {
        "name": "sample-detail07.jpg",
        "url": "sample-detail07.jpg",
        "label": "详解",
        "copy": "预测结果怎样与实验结构对照？先确认残基编号一致，再标记差异。"
      }
    ],
    "pptx": "decks/07.pptx",
    "bytes": 6509979
  },
  {
    "lane": "design",
    "title": "城市文化展馆",
    "scene": "建筑设计",
    "lead": "从街角、入口到展厅，观察不同立面和采光方式怎样引导参观者。",
    "pages": [
      {
        "name": "sample-cover08.jpg",
        "url": "sample-cover08.jpg",
        "label": "封面",
        "copy": "从街角、入口到展厅，观察不同立面和采光方式怎样引导参观者。"
      },
      {
        "name": "sample-case08.jpg",
        "url": "sample-case08.jpg",
        "label": "方案",
        "copy": "副标题 建筑设计方案。入口退让｜留出街角集散空间；中庭采光｜以高窗引入漫射光；展厅回游｜环形路径连接常设展与临展。标出主入口、共享中庭、出口。"
      },
      {
        "name": "sample-detail08.jpg",
        "url": "sample-detail08.jpg",
        "label": "详解",
        "copy": "中庭的一天，光从哪里来？比较清晨、正午和傍晚的采光。"
      }
    ],
    "pptx": "decks/08.pptx",
    "bytes": 8525663
  },
  {
    "lane": "contest",
    "title": "校园旧书循环站",
    "scene": "公益创业",
    "lead": "以一本书从捐赠到再次借出的过程，说明登记、修补与转交。",
    "pages": [
      {
        "name": "sample-cover09.jpg",
        "url": "sample-cover09.jpg",
        "label": "封面",
        "copy": "以一本书从捐赠到再次借出的过程，说明登记、修补与转交。"
      },
      {
        "name": "sample-case09.jpg",
        "url": "sample-case09.jpg",
        "label": "方案",
        "copy": "收书登记｜核对书名与版本；分级修复｜检查缺页和装订；上架流转｜记录借还时间。另列待修、可借、退出三种状态，借出记录不等同于受益人数。"
      },
      {
        "name": "sample-detail09.jpg",
        "url": "sample-detail09.jpg",
        "label": "详解",
        "copy": "一本旧书的去向。分别画完整可读的旧书、散页但可以修补的旧书、严重霉变的旧书。说明如何核对版本和缺页，怎样预约修补，怎样隔离不合格书，末尾用借阅标签记录上架位置。"
      }
    ],
    "pptx": "decks/09.pptx",
    "bytes": 8014795
  },
  {
    "lane": "research",
    "title": "城市热岛的街区差异",
    "scene": "地理研究",
    "lead": "同一时段、相似天气下对比树荫、路面和街谷的温度记录。",
    "pages": [
      {
        "name": "sample-cover10.jpg",
        "url": "sample-cover10.jpg",
        "label": "封面",
        "copy": "同一时段、相似天气下对比树荫、路面和街谷的温度记录。"
      },
      {
        "name": "sample-case10.jpg",
        "url": "sample-case10.jpg",
        "label": "方案",
        "copy": "街谷断面｜标出树冠、测点和建筑高度；同步观测｜记录时刻、风速和遮阴；配对比较｜区分地表温度与空气温度。热色分布仅为示意。"
      },
      {
        "name": "sample-detail10.jpg",
        "url": "sample-detail10.jpg",
        "label": "详解",
        "copy": "同一条路，树荫下和太阳下。对照树冠覆盖和无遮挡的两段柏油路，标明测温点、时刻、离地高度。比较气温与地表温度传感器位置，提醒观察期间同时记录风速和云量。"
      }
    ],
    "pptx": "decks/10.pptx",
    "bytes": 8434146
  },
  {
    "lane": "design",
    "title": "沿江书店的光与动线",
    "scene": "空间设计",
    "lead": "分开通行、停留和安静阅读的路径，检查窗边眩光。",
    "pages": [
      {
        "name": "sample-cover11.jpg",
        "url": "sample-cover11.jpg",
        "label": "封面",
        "copy": "分开通行、停留和安静阅读的路径，检查窗边眩光。"
      },
      {
        "name": "sample-case11.jpg",
        "url": "sample-case11.jpg",
        "label": "方案",
        "copy": "入口书台｜给经过的人留出浏览距离；临窗长桌｜侧向采光，避开直射；内侧书廊｜降低穿行干扰。标出座位视线、采光路径与主通道。"
      },
      {
        "name": "sample-detail11.jpg",
        "url": "sample-detail11.jpg",
        "label": "详解",
        "copy": "靠窗的座位怎样避开眩光。沿江书店同一扇窗的清晨、正午、傍晚光影，细部说明斜放阅读桌、百叶片角度与低位阅读灯，画出视线和反射方向。"
      }
    ],
    "pptx": "decks/11.pptx",
    "bytes": 7717375
  },
  {
    "lane": "contest",
    "title": "果园分级装箱",
    "scene": "技能竞赛",
    "lead": "用同一批苹果演示外观检查、尺寸复核和装箱交接。",
    "pages": [
      {
        "name": "sample-cover12.jpg",
        "url": "sample-cover12.jpg",
        "label": "封面",
        "copy": "用同一批苹果演示外观检查、尺寸复核和装箱交接。"
      },
      {
        "name": "sample-case12.jpg",
        "url": "sample-case12.jpg",
        "label": "方案",
        "copy": "进场登记地块和采收批次；逐果检查碰伤、裂口与果径；装箱后对照等级标签和称重记录。发现混装时按批次回查，不虚构产量。"
      },
      {
        "name": "sample-detail12.jpg",
        "url": "sample-detail12.jpg",
        "label": "详解",
        "copy": "装箱前再查一遍。果径分档后展示果梗朝向、隔板支撑、箱盖间隙和侧面批次标签四处特写。区分擦伤与碰压，出现同一位置压伤要回看托盘格与箱内余量。"
      }
    ],
    "pptx": "decks/12.pptx",
    "bytes": 7930831
  },
  {
    "lane": "design",
    "title": "纸影灯的折叠实验",
    "scene": "灯具设计",
    "lead": "对照山折与谷折，说明纸面怎样把光线引向桌面。",
    "pages": [
      {
        "name": "sample-cover13.jpg",
        "url": "sample-cover13.jpg",
        "label": "封面",
        "copy": "对照山折与谷折，说明纸面怎样把光线引向桌面。"
      },
      {
        "name": "sample-case13.jpg",
        "url": "sample-case13.jpg",
        "label": "方案",
        "copy": "连续山折｜形成外棱；谷折内收｜隐藏接缝；下沿开口｜比较桌面光斑。保持光源与悬挂高度不变。"
      },
      {
        "name": "sample-detail13.jpg",
        "url": "sample-detail13.jpg",
        "label": "详解",
        "copy": "同一盏灯的三种折距。同一乳白纸灯，密折、中折和疏折，画出展开轮廓与投墙光斑，控制光源、灯距和纸材不变，比较亮暗过渡和折线投影。"
      }
    ],
    "pptx": "decks/13.pptx",
    "bytes": 5739213
  },
  {
    "lane": "contest",
    "title": "老街无障碍踏勘",
    "scene": "社区服务",
    "lead": "把门槛、绕路和坡段标回同一条步行路线。",
    "pages": [
      {
        "name": "sample-cover14.jpg",
        "url": "sample-cover14.jpg",
        "label": "封面",
        "copy": "把门槛、绕路和坡段标回同一条步行路线。"
      },
      {
        "name": "sample-case14.jpg",
        "url": "sample-case14.jpg",
        "label": "方案",
        "copy": "从车站到社区中心。入口记录门槛高度；转角测量净宽；坡段记录长度与高差。对照同一方向的全景和局部照，复走后标出仍需绕行处。"
      },
      {
        "name": "sample-detail14.jpg",
        "url": "sample-detail14.jpg",
        "label": "详解",
        "copy": "轮椅经过街角时。俯视街角转弯路径，标出坡口、井盖、临停车辆与台阶，放大最窄处，现场记录净宽与障碍位置。补充从轮椅视角复走检验的流程。"
      }
    ],
    "pptx": "decks/14.pptx",
    "bytes": 9258581
  },
  {
    "lane": "research",
    "title": "一场雨怎样穿过校园",
    "scene": "水文观测",
    "lead": "对比草地和铺装的积水过程，说明观测计划如何排除坡度差异。",
    "pages": [
      {
        "name": "sample-cover15.jpg",
        "url": "sample-cover15.jpg",
        "label": "封面",
        "copy": "对比草地和铺装的积水过程，说明观测计划如何排除坡度差异。"
      },
      {
        "name": "sample-case15.jpg",
        "url": "sample-case15.jpg",
        "label": "方案",
        "copy": "配对选择坡度相近的点位；统一雨量与起止时间；记录积水开始和退去的时刻。曲线横轴时间，纵轴水深，示意不填测量值。"
      },
      {
        "name": "sample-detail15.jpg",
        "url": "sample-detail15.jpg",
        "label": "详解",
        "copy": "从雨水花园到溢流口。画雨中的校园花园长剖面，标记进水缺口、下凹绿地、覆盖层、渗透层和高位溢流口。雨后量积水深度、拍固定点照片，重复观测直至退水。"
      }
    ],
    "pptx": "decks/15.pptx",
    "bytes": 10215156
  },
  {
    "lane": "design",
    "title": "榫卯边几的收纳结构",
    "scene": "家具设计",
    "lead": "从桌面、托盘和框架的装配关系看拆装顺序。",
    "pages": [
      {
        "name": "sample-cover16.jpg",
        "url": "sample-cover16.jpg",
        "label": "封面",
        "copy": "从桌面、托盘和框架的装配关系看拆装顺序。"
      },
      {
        "name": "sample-case16.jpg",
        "url": "sample-case16.jpg",
        "label": "方案",
        "copy": "桌面下留出取物空间；托盘沿木轨推入；框架用榫肩定位。先检查抽拉干涉，再看连接是否松动。"
      },
      {
        "name": "sample-detail16.jpg",
        "url": "sample-detail16.jpg",
        "label": "详解",
        "copy": "抽屉拉开时，边几如何保持稳定。胡桃木边几同一角度的闭合、半开、全开，画滑轨限位、榫肩与支脚的三个细部，逐一解释防脱、抑制晃动和保持支撑。"
      }
    ],
    "pptx": "decks/16.pptx",
    "bytes": 7242166
  },
  {
    "lane": "research",
    "title": "古建木构病害测绘",
    "scene": "建筑保护",
    "lead": "把木柱表面裂纹位置与复查照片关联起来。",
    "pages": [
      {
        "name": "sample-cover18.jpg",
        "url": "sample-cover18.jpg",
        "label": "封面",
        "copy": "把木柱表面裂纹位置与复查照片关联起来。"
      },
      {
        "name": "sample-case18.jpg",
        "url": "sample-case18.jpg",
        "label": "方案",
        "copy": "按轴线与构件编号；标注朝向和测点高度；同机位放置标尺复拍。区分表面痕迹与结构结论，图示不作安全鉴定。"
      },
      {
        "name": "sample-detail18.jpg",
        "url": "sample-detail18.jpg",
        "label": "详解",
        "copy": "木柱裂缝的复测记录。木柱正立面标定裂缝上下端，两次同机位照片的手绘对照，放大标尺和裂缝最宽处。记录温湿度、测点和日期，区分表面色差与实际裂口。"
      }
    ],
    "pptx": "decks/17.pptx",
    "bytes": 8943689
  },
  {
    "lane": "design",
    "title": "海岸博物馆导视",
    "scene": "视觉系统",
    "lead": "用入口、楼层和展柜三个尺度区分导视信息。",
    "pages": [
      {
        "name": "sample-cover19.jpg",
        "url": "sample-cover19.jpg",
        "label": "封面",
        "copy": "用入口、楼层和展柜三个尺度区分导视信息。"
      },
      {
        "name": "sample-case19.jpg",
        "url": "sample-case19.jpg",
        "label": "方案",
        "copy": "远看入口与方向；中距离看展区名称；近看展品说明。用色带与文字同时编码，转角前重复方向。"
      },
      {
        "name": "sample-detail19.jpg",
        "url": "sample-detail19.jpg",
        "label": "详解",
        "copy": "从门厅到鲸类展厅。一条连续路径对应入口总索引、分叉箭头、展厅门牌和展品说明，绘出同一鲸尾符号在四种尺度上的使用，说明站立和坐姿的视线检查。"
      }
    ],
    "pptx": "decks/18.pptx",
    "bytes": 6723134
  },
  {
    "lane": "contest",
    "title": "共享单车调度演练",
    "scene": "运营方案",
    "lead": "从站点清点到闭环复查，解释早高峰调度。",
    "pages": [
      {
        "name": "sample-cover20.jpg",
        "url": "sample-cover20.jpg",
        "label": "封面",
        "copy": "从站点清点到闭环复查，解释早高峰调度。"
      },
      {
        "name": "sample-case20.jpg",
        "url": "sample-case20.jpg",
        "label": "方案",
        "copy": "早高峰前清点余车与空位；调出站核车号，接收站核数量；高峰后重查缺车点。分开记录调度量与实际借车量。"
      },
      {
        "name": "sample-detail20.jpg",
        "url": "sample-detail20.jpg",
        "label": "详解",
        "copy": "早高峰结束后的车辆回流。以地铁出口和校园门口示意早间供需反转，画调度前、转运中、停放后三个时点；核对可用车辆、故障车辆与空余泊位，防止堵塞盲道。"
      }
    ],
    "pptx": "decks/19.pptx",
    "bytes": 8695709
  },
  {
    "lane": "research",
    "title": "河岸鸟类样线调查",
    "scene": "野外调查",
    "lead": "标出样线范围和观察方向，说明如何减少重复计数。",
    "pages": [
      {
        "name": "sample-cover21.jpg",
        "url": "sample-cover21.jpg",
        "label": "封面",
        "copy": "标出样线范围和观察方向，说明如何减少重复计数。"
      },
      {
        "name": "sample-case21.jpg",
        "url": "sample-case21.jpg",
        "label": "方案",
        "copy": "固定路线与观察时段；记录首次发现位置、方向与数量；沿同一方向追踪移动个体。无法确认时保留疑似重复标记。"
      },
      {
        "name": "sample-detail21.jpg",
        "url": "sample-detail21.jpg",
        "label": "详解",
        "copy": "如何避免重复计数。同一只白鹭从芦苇边起飞又落向浅滩的连续图，标出两个观察点的重叠视野。对齐时间、飞行方向和羽色特征，保留无法确认的记录，分开报告。"
      }
    ],
    "pptx": "decks/20.pptx",
    "bytes": 10223372
  },
  {
    "lane": "design",
    "title": "青瓷茶具的握持尺度",
    "scene": "器物设计",
    "lead": "把壶把、出水和杯沿细节放在同一使用场景里。",
    "pages": [
      {
        "name": "sample-cover22.jpg",
        "url": "sample-cover22.jpg",
        "label": "封面",
        "copy": "把壶把、出水和杯沿细节放在同一使用场景里。"
      },
      {
        "name": "sample-case22.jpg",
        "url": "sample-case22.jpg",
        "label": "方案",
        "copy": "执壶时手指避开壶身；倾倒时观察水束与回流；杯沿圆角贴合唇部。对照空壶与满壶的握持差别。"
      },
      {
        "name": "sample-detail22.jpg",
        "url": "sample-detail22.jpg",
        "label": "详解",
        "copy": "一壶茶从提起到收水。侧视青瓷茶壶三段动作，提把、倾注和收水，画壶把指间余量、盖钮与壶嘴水线特写。解释怎样观察握持、出水连续性和挂水。"
      }
    ],
    "pptx": "decks/21.pptx",
    "bytes": 6461372
  },
  {
    "lane": "contest",
    "title": "社区雨伞修补铺",
    "scene": "志愿服务",
    "lead": "拆解接件、修补和返还三项责任。",
    "pages": [
      {
        "name": "sample-cover23.jpg",
        "url": "sample-cover23.jpg",
        "label": "封面",
        "copy": "拆解接件、修补和返还三项责任。"
      },
      {
        "name": "sample-case23.jpg",
        "url": "sample-case23.jpg",
        "label": "方案",
        "copy": "接件先贴号，登记破损部位；修补后开合确认；返还时核对领取牌。待修、已修与已领三种状态分开记录。"
      },
      {
        "name": "sample-detail23.jpg",
        "url": "sample-detail23.jpg",
        "label": "详解",
        "copy": "雨伞修好后怎样验收。连续展示伞面补缝、伞骨连接、开合顺畅与滴水试验，标出常见卡点和遗漏针脚，说明凭号领取前核对编号和修复项目。"
      }
    ],
    "pptx": "decks/22.pptx",
    "bytes": 8801128
  },
  {
    "lane": "research",
    "title": "夜间灯光与城市边界",
    "scene": "空间分析",
    "lead": "用同一尺度的两期影像辨别灯光扩展与建成区变化。",
    "pages": [
      {
        "name": "sample-cover24.jpg",
        "url": "sample-cover24.jpg",
        "label": "封面",
        "copy": "用同一尺度的两期影像辨别灯光扩展与建成区变化。"
      },
      {
        "name": "sample-case24.jpg",
        "url": "sample-case24.jpg",
        "label": "方案",
        "copy": "统一栅格尺度和观测月份；剔除临时强光；叠加道路与用地图斑复核。灯光变亮不能直接证明城市扩张。"
      },
      {
        "name": "sample-detail24.jpg",
        "url": "sample-detail24.jpg",
        "label": "详解",
        "copy": "亮区扩大就代表建成区增加吗？。地图对照工业照明、快速路和住宅区不同光斑形态。结合白天影像和地块边界复核，标明临时施工照明和水面反射造成的误判。"
      }
    ],
    "pptx": "decks/23.pptx",
    "bytes": 7992745
  },
  {
    "lane": "design",
    "title": "山野茶礼包装",
    "scene": "包装设计",
    "lead": "从运输保护到开盒展示，说明纸托的折叠方式。",
    "pages": [
      {
        "name": "sample-cover25.jpg",
        "url": "sample-cover25.jpg",
        "label": "封面",
        "copy": "从运输保护到开盒展示，说明纸托的折叠方式。"
      },
      {
        "name": "sample-case25.jpg",
        "url": "sample-case25.jpg",
        "label": "方案",
        "copy": "外盒承托｜边角留缓冲；纸托分隔｜固定罐体；提带起盒｜减少翻找。标出压痕线、插舌与开口方向。"
      },
      {
        "name": "sample-detail25.jpg",
        "url": "sample-detail25.jpg",
        "label": "详解",
        "copy": "开盒后的第二次使用。茶礼外盒拆开后作为收纳盒，内托独立取出，茶罐排成一列。展开图标明插舌、折线、提带和可分离纸托，说明拆装次序。"
      }
    ],
    "pptx": "decks/24.pptx",
    "bytes": 8250557
  },
  {
    "lane": "contest",
    "title": "冷链交接异常复盘",
    "scene": "物流竞赛",
    "lead": "把温度记录与装卸时间放在同一条时间线上。",
    "pages": [
      {
        "name": "sample-cover26.jpg",
        "url": "sample-cover26.jpg",
        "label": "封面",
        "copy": "把温度记录与装卸时间放在同一条时间线上。"
      },
      {
        "name": "sample-case26.jpg",
        "url": "sample-case26.jpg",
        "label": "方案",
        "copy": "装车核批次和仪器时间；在途对照开门记录；签收检查箱体。遇温度波动，先核对设备与时间，再追查对应环节。无虚构数据。"
      },
      {
        "name": "sample-detail26.jpg",
        "url": "sample-detail26.jpg",
        "label": "详解",
        "copy": "温度异常发生在哪一步？。画同一批草莓从预冷、装车、运输到开厢的连续过程，用不标数字的示意温度曲线对应开门时段，核对仪器时钟与位置，区分空气温度和果心温度。"
      }
    ],
    "pptx": "decks/25.pptx",
    "bytes": 7034044
  },
  {
    "lane": "research",
    "title": "纸张纹理与吸墨差异",
    "scene": "材料实验",
    "lead": "在相同纸样面积和滴墨条件下比较边缘扩散。",
    "pages": [
      {
        "name": "sample-cover27.jpg",
        "url": "sample-cover27.jpg",
        "label": "封面",
        "copy": "在相同纸样面积和滴墨条件下比较边缘扩散。"
      },
      {
        "name": "sample-case27.jpg",
        "url": "sample-case27.jpg",
        "label": "方案",
        "copy": "统一滴量与纸样方向；固定光照和拍摄距离；按同一时间间隔提取扩散轮廓。记录长径与短径，保留原始照片。"
      },
      {
        "name": "sample-detail27.jpg",
        "url": "sample-detail27.jpg",
        "label": "详解",
        "copy": "一滴墨的扩散过程。同体积墨滴在两种纸面上的初始、扩散、干燥三时点对照，放大纤维方向与墨迹边缘，说明统一滴液高度和拍摄尺度，记录长轴与短轴。"
      }
    ],
    "pptx": "decks/26.pptx",
    "bytes": 9029740
  },
  {
    "lane": "design",
    "title": "旧厂房里的阅读空间",
    "scene": "室内更新",
    "lead": "保留桁架和高窗，用新的夹层组织阅读与活动空间。",
    "pages": [
      {
        "name": "sample-cover28.jpg",
        "url": "sample-cover28.jpg",
        "label": "封面",
        "copy": "保留桁架和高窗，用新的夹层组织阅读与活动空间。"
      },
      {
        "name": "sample-case28.jpg",
        "url": "sample-case28.jpg",
        "label": "方案",
        "copy": "保留高窗采光；书架形成安静边界；活动区靠近出入口。对照日常阅读和周末分享两种布置。"
      },
      {
        "name": "sample-detail28.jpg",
        "url": "sample-detail28.jpg",
        "label": "详解",
        "copy": "高窗下的一排阅读桌。红砖厂房剖透视，沿窗安静座位，中部共享长桌，入口为交流区，画声学吊片、书架分隔与高侧窗遮阳三处细节，说明原钢架保留方式。"
      }
    ],
    "pptx": "decks/27.pptx",
    "bytes": 8890867
  },
  {
    "lane": "contest",
    "title": "候鸟友好观景点",
    "scene": "生态公益",
    "lead": "在观鸟路线中标出停留边界和引导岗位。",
    "pages": [
      {
        "name": "sample-cover29.jpg",
        "url": "sample-cover29.jpg",
        "label": "封面",
        "copy": "在观鸟路线中标出停留边界和引导岗位。"
      },
      {
        "name": "sample-case29.jpg",
        "url": "sample-case29.jpg",
        "label": "方案",
        "copy": "入口说明行为约定；栈道设置观察方向；志愿者记录异常干扰。把游客数量、观测记录与干扰事件分开统计。"
      },
      {
        "name": "sample-detail29.jpg",
        "url": "sample-detail29.jpg",
        "label": "详解",
        "copy": "观察窗为什么退到芦苇后面。木栈道转折入口、遮蔽墙和湿地鸟群侧视剖面，分别表示鸟与人的视线。对照直冲岸边与后退隐蔽两条路径，说明降低噪声、避免强光和预留退让空间。"
      }
    ],
    "pptx": "decks/28.pptx",
    "bytes": 9131506
  },
  {
    "lane": "research",
    "title": "海滩砂粒的分选特征",
    "scene": "地貌研究",
    "lead": "用横跨潮间带的样带比较颗粒组成。",
    "pages": [
      {
        "name": "sample-cover30.jpg",
        "url": "sample-cover30.jpg",
        "label": "封面",
        "copy": "用横跨潮间带的样带比较颗粒组成。"
      },
      {
        "name": "sample-case30.jpg",
        "url": "sample-case30.jpg",
        "label": "方案",
        "copy": "记录高潮线到低潮线的点位；按同一筛孔序列分样；以各级质量占比做比较。记录潮位和取样深度，不预设变化方向。"
      },
      {
        "name": "sample-detail30.jpg",
        "url": "sample-detail30.jpg",
        "label": "详解",
        "copy": "筛分后怎样读取粒径分布。从上到下逐级变细的套筛，旁边展示各筛层的砂粒微距和对应的称量盘。分别记录各层质量，核对总质量，再比较不同样点的分布宽度。"
      }
    ],
    "pptx": "decks/29.pptx",
    "bytes": 8238531
  },
  {
    "lane": "design",
    "title": "可折叠展台",
    "scene": "展陈设计",
    "lead": "从运输箱到展示台，让每个构件都能回到原位。",
    "pages": [
      {
        "name": "sample-cover31.jpg",
        "url": "sample-cover31.jpg",
        "label": "封面",
        "copy": "从运输箱到展示台，让每个构件都能回到原位。"
      },
      {
        "name": "sample-case31.jpg",
        "url": "sample-case31.jpg",
        "label": "方案",
        "copy": "折叠框架编号入箱；打开框架固定连接件；装入台板与展示面。收纳时按编号检查缺件。"
      },
      {
        "name": "sample-detail31.jpg",
        "url": "sample-detail31.jpg",
        "label": "详解",
        "copy": "从运输箱到完整展台。展示银色支架展开、橙色接头锁定、面板扣入、展台调平四个动作，放大锁扣止挡和支脚细节，说明拆收时按相反顺序分类入箱。"
      }
    ],
    "pptx": "decks/30.pptx",
    "bytes": 6126278
  },
  {
    "lane": "design",
    "title": "竹里有光",
    "scene": "工艺设计",
    "lead": "用编织密度、光斑和餐桌试挂，展示一盏竹灯从选材到试用的过程。",
    "pages": [
      {
        "name": "weave.jpg",
        "url": "weave.jpg",
        "label": "封面"
      },
      {
        "name": "weave1.jpg",
        "url": "weave1.jpg",
        "label": "疏密"
      },
      {
        "name": "weave2.jpg",
        "url": "weave2.jpg",
        "label": "收口"
      },
      {
        "name": "weave3.jpg",
        "url": "weave3.jpg",
        "label": "试挂"
      },
      {
        "name": "weave4.jpg",
        "url": "weave4.jpg",
        "label": "对照"
      }
    ]
  },
  {
    "lane": "contest",
    "title": "稻田巡诊",
    "scene": "农业项目路演",
    "lead": "从叶色异常找到问题地块，用现场复查说明团队接下来要做什么。",
    "pages": [
      {
        "name": "field.jpg",
        "url": "field.jpg",
        "label": "封面"
      },
      {
        "name": "field1.jpg",
        "url": "field1.jpg",
        "label": "定位"
      },
      {
        "name": "field2.jpg",
        "url": "field2.jpg",
        "label": "复查"
      },
      {
        "name": "field3.jpg",
        "url": "field3.jpg",
        "label": "记录"
      },
      {
        "name": "field4.jpg",
        "url": "field4.jpg",
        "label": "回访"
      }
    ]
  },
  {
    "lane": "research",
    "title": "深蓝滑翔",
    "scene": "观测方案",
    "lead": "从海表的温度差异讲到水下观测，再核对测温记录与实际深度。",
    "pages": [
      {
        "name": "ocean.jpg",
        "url": "ocean.jpg",
        "label": "封面"
      },
      {
        "name": "ocean1.jpg",
        "url": "ocean1.jpg",
        "label": "温度"
      },
      {
        "name": "ocean2.jpg",
        "url": "ocean2.jpg",
        "label": "原理"
      },
      {
        "name": "ocean3.jpg",
        "url": "ocean3.jpg",
        "label": "记录"
      },
      {
        "name": "ocean4.jpg",
        "url": "ocean4.jpg",
        "label": "校验"
      }
    ]
  }
];
const libraryDecks=publicExamples.filter(entry=>entry.pptx);
