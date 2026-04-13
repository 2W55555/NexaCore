import{d as le,z as ne,B as C,c as m,b as oe,e as o,w as n,f as w,g as p,o as i,C as ae,F,r as I,q as ie,a as t,t as v,m as _,k as d,s as B,i as O,l as re,x as q,E as f,D as de}from"./index-CdXbQTgz.js";import{M as pe}from"./index-_Dy2zPzC.js";import{_ as ue}from"./_plugin-vue_export-helper-DlAUqK2U.js";const me={class:"templates-page"},ce={class:"card-header"},ve={width:"14",height:"14",viewBox:"0 0 24 24",fill:"none",stroke:"currentColor","stroke-width":"2",style:{"margin-right":"4px"}},fe={class:"template-list"},_e=["onClick"],ge={class:"tpl-header"},we={class:"tpl-name"},ye={class:"tpl-badges"},ke={class:"tpl-desc"},xe={class:"tpl-meta"},he={class:"use-count"},Ce={class:"tpl-actions"},be={class:"card-header"},Ve={class:"card-title"},ze={width:"14",height:"14",viewBox:"0 0 24 24",fill:"none",stroke:"currentColor","stroke-width":"2",style:{"margin-right":"4px"}},Te={width:"14",height:"14",viewBox:"0 0 24 24",fill:"none",stroke:"currentColor","stroke-width":"2",style:{"margin-right":"4px"}},Me={class:"editor-toolbar"},Be={class:"detected-vars"},Se={class:"var-desc"},$e={key:0,class:"empty-hint"},Le={class:"preset-templates"},Ae={class:"preset-grid"},He={class:"empty-state"},Fe={width:"16",height:"16",viewBox:"0 0 24 24",fill:"none",stroke:"currentColor","stroke-width":"2",style:{"margin-right":"6px"}},Ie={class:"preview-variables"},Oe=["innerHTML"],Re="使用 {{变量名}} 定义变量占位符",Ue="未检测到变量，请在内容中使用 {{变量名}} 格式定义",De=le({__name:"Templates",setup(Ee){const P=new pe;function j(l){return"{{"+l+"}}"}const S=w(!1),$=w([]),c=w(null),g=w(!1),L=w(!1),a=re({name:"",description:"",template_content:""}),y=w({}),b=q(()=>{const l=a.template_content.match(/\{\{(\w+)\}\}/g)||[],e=[...new Set(l.map(u=>u.replace(/\{\{|\}\}/g,"")))],r={brand:"品牌名称",brand_en:"品牌英文名",duration_min:"最短时长",duration_max:"最长时长",hook_seconds:"钩子时长",word_count_min:"最少字数",word_count_max:"最多字数",style_options:"风格选项",example_models:"示例车型",mid1_end:"中段1结束",mid2_end:"中段2结束",mid3_end:"中段3结束",model_name:"车型名称",price_range:"价格区间",promotions:"优惠政策",target_audience:"目标受众"};return e.map(u=>({name:u,label:r[u]||u}))}),G=q(()=>{let l=a.template_content;for(const[e,r]of Object.entries(y.value))l=l.replaceAll("{{"+e+"}}",r);return P.render(l)});ne(()=>V());async function V(){S.value=!0;try{const l=await C.get("/templates");$.value=l.data}finally{S.value=!1}}function J(l){c.value=l.id,g.value=!1,a.name=l.name,a.description=l.description||"",a.template_content=l.template_content}function R(){c.value=null,g.value=!0,a.name="",a.description="",a.template_content=`# Role

你是一位专业的汽车短视频编导，擅长创作高转化口播脚本。

## 背景信息

- 品牌：广汽传祺
- 核心卖点：空间大、动力强、性价比高
- 目标受众：追求性价比的家庭用户

## Task

根据用户提供的【主题词】，撰写包含【拍摄画面】+【口播台词】的短视频脚本。

## Constraints

1. 时长控制在{{duration_min || 15}}-{{duration_max || 30}}秒内
2. 开头必须有强力钩子，吸引观众停留
3. 拒绝书面语，必须口语化、通俗易懂
4. 场景以4S店内为主，可适当外景
5. 突出车型的核心卖点{{style_options || '空间、动力、性价比'}}

## Script Structure

### 开场钩子（0-5秒）
- 用问题或痛点引发共鸣
- 数据或对比制造反差

### 核心卖点（5-20秒）
- 逐一展示产品优势
- 结合实际使用场景

### 结尾引导（最后5秒）
- 价格或优惠信息
- 引导到店或留资

## Output Format

使用以下表格格式输出：

| 场景 | 时长 | 运镜 | 画面 | 台词 |
|------|------|------|------|------|
| 开场 | 5秒 | ... | ... | [钩子台词] |
| 中段 | 20秒 | ... | ... | [卖点台词] |
| 结尾 | 5秒 | ... | ... | [留资台词] |

## 注意

- 所有台词必须口语化
- 避免夸大宣传
- 符合广告法要求
`}const U={standard:`# Role

你是一位专业的汽车短视频编导，擅长创作高转化口播脚本。

## Task

根据用户提供的【主题词】，撰写包含【拍摄画面】+【口播台词】的短视频脚本。

## Constraints

1. 时长控制在15-30秒内
2. 开头必须有强力钩子
3. 拒绝书面语，必须口语化
4. 场景以4S店内为主

## Output Format

| 场景 | 运镜 | 画面 | 台词 |
|---|---|---|---|
| 开头 | ... | ... | [钩子] |
| 中段 | ... | ... | [核心卖点] |
| 结尾 | ... | ... | [留资引导] |
`,detailed:`# Role

你是一位专业的汽车短视频编导，擅长创作深度讲解类口播脚本。

## Task

根据用户提供的【主题词】，撰写60秒左右的深度讲解脚本。

## Constraints

1. 时长控制在45-60秒
2. 开头用痛点或数据引发兴趣
3. 中段深入解析产品特点
4. 拒绝书面语，必须口语化
5. 适当加入专业术语增强可信度

## Output Format

### 开场（10秒）
[引发兴趣的钩子]

### 正文（40秒）
[分段展示卖点，每段10秒左右]

### 结尾（10秒）
[总结+行动引导]

## Script

请按照以上格式撰写完整脚本。
`,short:`# Role

你是一位专业的汽车短视频编导，擅长创作15秒快剪口播脚本。

## Task

根据用户提供的【主题词】，撰写15秒内的快剪口播脚本。

## Constraints

1. 时长严格控制在15秒内
2. 单点突破，只讲一个核心卖点
3. 台词简洁有力，节奏快
4. 必须口语化，有冲击力

## Output Format

| 场景 | 时长 | 运镜 | 台词 |
|---|---|---|---|
| 开头 | 3秒 | ... | [强力钩子] |
| 卖点 | 8秒 | ... | [核心卖点] |
| 结尾 | 4秒 | ... | [留资引导] |
`,emotional:`# Role

你是一位擅长故事化叙事的汽车短视频编导。

## Task

根据用户提供的【主题词】，撰写情感共鸣类口播脚本。

## Constraints

1. 时长控制在30-45秒
2. 用故事或场景引发情感共鸣
3. 将产品卖点融入故事中
4. 拒绝硬广感，要自然植入
5. 结尾要有温度，引导情感认同

## Output Format

### 故事背景
[交代场景和人物]

### 冲突/痛点
[描述遇到的问题]

### 产品解决方案
[自然引入车型亮点]

### 情感升华
[温暖收尾，建立认同]

## Script

请按照以上结构撰写完整脚本。
`};function z(l){U[l]&&(a.template_content=U[l],f.success("已加载预设模板"))}async function K(){if(!a.name.trim()){f.warning("请输入模板名称");return}if(!a.template_content.trim()){f.warning("请输入模板内容");return}try{if(g.value||!c.value){const l=await C.post("/templates",{name:a.name,description:a.description,template_content:a.template_content});c.value=l.data.id,g.value=!1,f.success("模板创建成功")}else await C.put("/templates/"+c.value,{name:a.name,description:a.description,template_content:a.template_content}),f.success("保存成功");V()}catch{}}async function Q(l){if(l.is_system){f.warning("系统内置模板不能删除");return}await C.delete("/templates/"+l.id),f.success("已删除"),c.value===l.id&&(c.value=null),V()}async function W(l){await C.post("/templates/"+l.id+"/set-default"),f.success("已将「"+l.name+"」设为默认"),V()}function X(){y.value={},b.value.forEach(l=>{y.value[l.name]=""}),L.value=!0}function A(l){const e=document.querySelector(".template-editor .el-textarea__inner");if(!e)return;const r=e.selectionStart,u=e.selectionEnd,T=a.template_content,k="{{"+l+"}}";a.template_content=T.slice(0,r)+k+T.slice(u),setTimeout(()=>{e.focus(),e.setSelectionRange(r+k.length,r+k.length)},50)}function Y(l){a.template_content=a.template_content.replaceAll("{{"+l+"}}",l)}return(l,e)=>{const r=p("el-button"),u=p("el-tag"),T=p("el-popconfirm"),k=p("el-empty"),H=p("el-card"),D=p("el-col"),Z=p("el-space"),M=p("el-input"),x=p("el-form-item"),E=p("el-divider"),N=p("el-form"),ee=p("el-row"),te=p("el-dialog"),se=de("loading");return i(),m("div",me,[e[40]||(e[40]=oe('<div class="page-header" data-v-856983ef><div class="header-left" data-v-856983ef><h1 class="page-title" data-v-856983ef><svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" data-v-856983ef><path d="M12 20h9" data-v-856983ef></path><path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z" data-v-856983ef></path></svg> 提示词工作台 </h1><p class="page-subtitle" data-v-856983ef>管理AI脚本生成提示词模板</p></div></div>',1)),o(ee,{gutter:20},{default:n(()=>[o(D,{span:8},{default:n(()=>[o(H,{shadow:"never",class:"content-card list-card"},{header:n(()=>[t("div",ce,[e[14]||(e[14]=t("span",{class:"card-title"},[t("svg",{width:"18",height:"18",viewBox:"0 0 24 24",fill:"none",stroke:"currentColor","stroke-width":"2"},[t("path",{d:"M4 19.5A2.5 2.5 0 0 1 6.5 17H20"}),t("path",{d:"M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"})]),d(" 模板列表 ")],-1)),o(r,{type:"primary",size:"small",onClick:R},{default:n(()=>[(i(),m("svg",ve,[...e[12]||(e[12]=[t("line",{x1:"12",y1:"5",x2:"12",y2:"19"},null,-1),t("line",{x1:"5",y1:"12",x2:"19",y2:"12"},null,-1)])])),e[13]||(e[13]=d(" 新建模板 ",-1))]),_:1})])]),default:n(()=>[ae((i(),m("div",fe,[(i(!0),m(F,null,I($.value,s=>(i(),m("div",{key:s.id,class:ie(["template-item",{active:c.value===s.id}]),onClick:h=>J(s)},[t("div",ge,[t("span",we,v(s.name),1),t("div",ye,[s.is_default?(i(),_(u,{key:0,size:"small",type:"success",effect:"light"},{default:n(()=>[...e[15]||(e[15]=[d("默认",-1)])]),_:1})):B("",!0),s.is_system?(i(),_(u,{key:1,size:"small",type:"info",effect:"light"},{default:n(()=>[...e[16]||(e[16]=[d("系统",-1)])]),_:1})):B("",!0)])]),t("p",ke,v(s.description||"自定义AI提示词"),1),t("div",xe,[t("span",he,[e[17]||(e[17]=t("svg",{width:"12",height:"12",viewBox:"0 0 24 24",fill:"none",stroke:"currentColor","stroke-width":"2"},[t("polyline",{points:"22 12 18 12 15 21 9 3 6 12 2 12"})],-1)),d(" 使用 "+v(s.use_count||0)+" 次 ",1)]),t("div",Ce,[o(r,{text:"",size:"small",onClick:O(h=>W(s),["stop"]),disabled:s.is_default},{default:n(()=>[...e[18]||(e[18]=[d(" 设为默认 ",-1)])]),_:1},8,["onClick","disabled"]),o(T,{title:"确定删除此模板？",onConfirm:O(h=>Q(s),["stop"])},{reference:n(()=>[o(r,{text:"",size:"small",type:"danger",onClick:e[0]||(e[0]=O(()=>{},["stop"])),disabled:s.is_system},{default:n(()=>[...e[19]||(e[19]=[d(" 删除 ",-1)])]),_:1},8,["disabled"])]),_:2},1032,["onConfirm"])])])],10,_e))),128)),$.value.length===0?(i(),_(k,{key:0,description:"暂无模板，点击右上角创建"})):B("",!0)])),[[se,S.value]])]),_:1})]),_:1}),o(D,{span:16},{default:n(()=>[c.value||g.value?(i(),_(H,{key:0,shadow:"never",class:"content-card editor-card"},{header:n(()=>[t("div",be,[t("span",Ve,[e[20]||(e[20]=t("svg",{width:"18",height:"18",viewBox:"0 0 24 24",fill:"none",stroke:"currentColor","stroke-width":"2"},[t("path",{d:"M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"}),t("path",{d:"M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"})],-1)),d(" "+v(g.value?"新建模板":"编辑模板"),1)]),o(Z,null,{default:n(()=>[o(r,{size:"small",onClick:X},{default:n(()=>[(i(),m("svg",ze,[...e[21]||(e[21]=[t("path",{d:"M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"},null,-1),t("circle",{cx:"12",cy:"12",r:"3"},null,-1)])])),e[22]||(e[22]=d(" 预览效果 ",-1))]),_:1}),o(r,{type:"primary",size:"small",onClick:K},{default:n(()=>[(i(),m("svg",Te,[...e[23]||(e[23]=[t("path",{d:"M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"},null,-1),t("polyline",{points:"17 21 17 13 7 13 7 21"},null,-1),t("polyline",{points:"7 3 7 8 15 8"},null,-1)])])),e[24]||(e[24]=d(" 保存模板 ",-1))]),_:1})]),_:1})])]),default:n(()=>[o(N,{"label-width":"80px"},{default:n(()=>[o(x,{label:"模板名称"},{default:n(()=>[o(M,{modelValue:a.name,"onUpdate:modelValue":e[1]||(e[1]=s=>a.name=s),placeholder:"给模板起个名字",size:"large"},null,8,["modelValue"])]),_:1}),o(x,{label:"描述"},{default:n(()=>[o(M,{modelValue:a.description,"onUpdate:modelValue":e[2]||(e[2]=s=>a.description=s),placeholder:"简短描述此模板的用途"},null,8,["modelValue"])]),_:1}),o(x,{label:"模板内容"},{default:n(()=>[t("div",Me,[t("span",{class:"toolbar-hint"},v(Re)),o(E,{direction:"vertical"}),o(r,{size:"small",text:"",onClick:e[3]||(e[3]=s=>A("brand"))},{default:n(()=>[...e[25]||(e[25]=[d("插入品牌变量",-1)])]),_:1}),o(r,{size:"small",text:"",onClick:e[4]||(e[4]=s=>A("style_options"))},{default:n(()=>[...e[26]||(e[26]=[d("插入风格变量",-1)])]),_:1}),o(r,{size:"small",text:"",onClick:e[5]||(e[5]=s=>A("duration_min"))},{default:n(()=>[...e[27]||(e[27]=[d("插入时长变量",-1)])]),_:1})]),o(M,{modelValue:a.template_content,"onUpdate:modelValue":e[6]||(e[6]=s=>a.template_content=s),type:"textarea",rows:18,placeholder:"在此编写你的专属AI提示词...",class:"template-editor"},null,8,["modelValue"])]),_:1}),o(x,{label:"检测到的变量"},{default:n(()=>[t("div",Be,[(i(!0),m(F,null,I(b.value,s=>(i(),_(u,{key:s.name,closable:"",onClose:h=>Y(s.name),size:"small",effect:"plain",class:"var-tag"},{default:n(()=>[d(v(j(s.name))+" ",1),t("span",Se,"("+v(s.label)+")",1)]),_:2},1032,["onClose"]))),128)),b.value.length===0?(i(),m("span",$e,v(Ue))):B("",!0)])]),_:1})]),_:1}),t("div",Le,[e[32]||(e[32]=t("div",{class:"preset-title"},"💡 快捷使用预设模板",-1)),t("div",Ae,[t("div",{class:"preset-item",onClick:e[7]||(e[7]=s=>z("standard"))},[...e[28]||(e[28]=[t("span",{class:"preset-icon"},"📝",-1),t("span",{class:"preset-name"},"标准脚本",-1),t("span",{class:"preset-desc"},"15-30秒标准口播",-1)])]),t("div",{class:"preset-item",onClick:e[8]||(e[8]=s=>z("detailed"))},[...e[29]||(e[29]=[t("span",{class:"preset-icon"},"📊",-1),t("span",{class:"preset-name"},"详细讲解",-1),t("span",{class:"preset-desc"},"60秒深度解析",-1)])]),t("div",{class:"preset-item",onClick:e[9]||(e[9]=s=>z("short"))},[...e[30]||(e[30]=[t("span",{class:"preset-icon"},"⚡",-1),t("span",{class:"preset-name"},"短平快",-1),t("span",{class:"preset-desc"},"15秒快剪版本",-1)])]),t("div",{class:"preset-item",onClick:e[10]||(e[10]=s=>z("emotional"))},[...e[31]||(e[31]=[t("span",{class:"preset-icon"},"💖",-1),t("span",{class:"preset-name"},"情感共鸣",-1),t("span",{class:"preset-desc"},"故事化叙述版本",-1)])])])])]),_:1})):(i(),_(H,{key:1,shadow:"never",class:"content-card empty-editor"},{default:n(()=>[t("div",He,[e[35]||(e[35]=t("div",{class:"empty-icon"},[t("svg",{width:"80",height:"80",viewBox:"0 0 24 24",fill:"none",stroke:"currentColor","stroke-width":"1"},[t("path",{d:"M12 20h9"}),t("path",{d:"M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"})])],-1)),e[36]||(e[36]=t("h3",null,"选择一个模板开始编辑",-1)),e[37]||(e[37]=t("p",null,"或者创建一个新的模板",-1)),o(r,{type:"primary",onClick:R},{default:n(()=>[(i(),m("svg",Fe,[...e[33]||(e[33]=[t("line",{x1:"12",y1:"5",x2:"12",y2:"19"},null,-1),t("line",{x1:"5",y1:"12",x2:"19",y2:"12"},null,-1)])])),e[34]||(e[34]=d(" 创建我的第一个模板 ",-1))]),_:1})])]),_:1}))]),_:1})]),_:1}),o(te,{modelValue:L.value,"onUpdate:modelValue":e[11]||(e[11]=s=>L.value=s),title:"模板渲染预览",width:"700px",top:"5vh","destroy-on-close":""},{default:n(()=>[t("div",Ie,[e[38]||(e[38]=t("h5",null,"填写变量值：",-1)),o(N,{inline:!0,"label-width":"100px"},{default:n(()=>[(i(!0),m(F,null,I(b.value,s=>(i(),_(x,{key:s.name,label:s.label||s.name},{default:n(()=>[o(M,{modelValue:y.value[s.name],"onUpdate:modelValue":h=>y.value[s.name]=h,placeholder:"输入"+s.label,style:{width:"200px"}},null,8,["modelValue","onUpdate:modelValue","placeholder"])]),_:2},1032,["label"]))),128))]),_:1})]),o(E,null,{default:n(()=>[...e[39]||(e[39]=[d("渲染结果",-1)])]),_:1}),t("div",{class:"preview-result markdown-body",innerHTML:G.value},null,8,Oe)]),_:1},8,["modelValue"])])}}}),je=ue(De,[["__scopeId","data-v-856983ef"]]);export{je as default};
