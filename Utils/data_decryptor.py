import re
import json
import requests
from dotenv import load_dotenv
import os

# 加载环境变量
load_dotenv()

class DataDecryptor:
    def __init__(self):
        self.decrypt_url = os.getenv("DECRYPT_URL","")  # 解密接口的URL
        if not self.decrypt_url:
            raise ValueError(f"解密URL不存在，请检查是否配置解密接口，当前获取值:{self.decrypt_url}")

    def _decrypt_value(self, key):
        """请求解密接口，获取解密后的值"""
        try:
            response = requests.get(f"{self.decrypt_url}?key={key}")
            if response.status_code == 200:
                return response.json().get("data", "")
            else:
                # print(f"解密失败: {response.status_code}, {response.text}")
                return ""
        except requests.RequestException as e:
            print(f"请求解密接口失败: {e}")
            return ""

    def replace_encrypted_values(self, data):
        """递归遍历字典，查找加密字段并替换"""
        if isinstance(data, dict):
            return {key: self.replace_encrypted_values(value) for key, value in data.items()}
        elif isinstance(data, list):
            return [self.replace_encrypted_values(item) for item in data]
        elif isinstance(data, str):
            # 使用正则表达式查找加密格式的数据
            encrypted_pattern = r"_--_(.*?)_--_(.*?)_--_"
            matches = re.findall(encrypted_pattern, data)
            for match in matches:
                key = match[0]  # 提取解密的key
                encrypted_part = match[1]  # 提取加密数据的占位符
                decrypted_value = self._decrypt_value(key)  # 解密得到明文
                if decrypted_value:
                    # 将密文替换为明文
                    data = data.replace(f"_--_{key}_--_{encrypted_part}_--_", decrypted_value)
            return data
        else:
            return data


# 示例用法
if __name__ == "__main__":
    # decrypt_url = "https://test-data-security.edianzu.cn/data/decry"
    decryptor = DataDecryptor()

    # 假设你获取到了一个接口返回的数据
    json_data = '''
    {
    "code": 0,
    "message": "成功",
    "data": {
        "page": 1,
        "perPage": 20,
        "total": 239,
        "hasNext": true,
        "mode": "FULL",
        "data": [
            {
                "entId": 10432459,
                "entName": "_--_5GVVeT3Z0_--_厦门市**********_--_",
                "oldName": [],
                "judgeType": 0,
                "dataFrom": null,
                "judgeReason": 0,
                "entStatus": "在营（开业）企业",
                "staffSize": "-",
                "jobCount": null,
                "financingStage": null,
                "workAddress": "",
                "cityName": "",
                "entType": "有限责任公司（自然人投资或控股）",
                "entIndustry": "租赁和商务服务业",
                "registerDate": "2023-09-26",
                "updatedDate": "2025-03-24 20:44:32",
                "pushCrmDate": null,
                "judgeReasonLabel": "-"
            },
            {
                "entId": 10432455,
                "entName": "_--_5rRwgOvig_--_企来企*************_--_",
                "oldName": [],
                "judgeType": 0,
                "dataFrom": null,
                "judgeReason": 0,
                "entStatus": "在营（开业）企业",
                "staffSize": "-",
                "jobCount": null,
                "financingStage": null,
                "workAddress": "",
                "cityName": "",
                "entType": "有限责任公司（自然人投资或控股的法人独资）",
                "entIndustry": "租赁和商务服务业",
                "registerDate": "2025-03-06",
                "updatedDate": "2025-03-10 19:47:59",
                "pushCrmDate": null,
                "judgeReasonLabel": "-"
            },
            {
                "entId": 10432454,
                "entName": "_--_5fjczRT3P_--_重庆复********_--_",
                "oldName": [],
                "judgeType": 0,
                "dataFrom": null,
                "judgeReason": 0,
                "entStatus": "在营（开业）企业",
                "staffSize": "-",
                "jobCount": null,
                "financingStage": null,
                "workAddress": "",
                "cityName": "",
                "entType": "有限责任公司（自然人投资或控股）",
                "entIndustry": "批发和零售业",
                "registerDate": "2022-10-26",
                "updatedDate": "2025-02-20 18:39:49",
                "pushCrmDate": null,
                "judgeReasonLabel": "-"
            },
            {
                "entId": 10432452,
                "entName": "_--_5RnUk5ca3_--_重庆合*********_--_",
                "oldName": [],
                "judgeType": 0,
                "dataFrom": null,
                "judgeReason": 0,
                "entStatus": "在营（开业）企业",
                "staffSize": "-",
                "jobCount": null,
                "financingStage": null,
                "workAddress": "",
                "cityName": "",
                "entType": "有限责任公司(自然人投资或控股)",
                "entIndustry": "批发和零售业",
                "registerDate": "2024-11-12",
                "updatedDate": "2025-02-20 17:12:29",
                "pushCrmDate": null,
                "judgeReasonLabel": "-"
            },
            {
                "entId": 10432449,
                "entName": "_--_512CXHIpC_--_北京万********_--_",
                "oldName": [],
                "judgeType": 0,
                "dataFrom": null,
                "judgeReason": 0,
                "entStatus": "在营（开业）企业",
                "staffSize": "2人",
                "jobCount": null,
                "financingStage": null,
                "workAddress": "",
                "cityName": "",
                "entType": "有限责任公司(自然人独资)",
                "entIndustry": "批发和零售业",
                "registerDate": "2018-05-09",
                "updatedDate": "2025-02-13 15:03:12",
                "pushCrmDate": null,
                "judgeReasonLabel": "-"
            },
            {
                "entId": 10432448,
                "entName": "_--_5NbhF93cj_--_中广数*************_--_",
                "oldName": [
                    "_--_54jLwfCiy_--_北京中*********_--_",
                    "_--_5j2z5kANi_--_中广数*************_--_"
                ],
                "judgeType": 0,
                "dataFrom": null,
                "judgeReason": 0,
                "entStatus": "在营（开业）企业",
                "staffSize": "-",
                "jobCount": null,
                "financingStage": null,
                "workAddress": "",
                "cityName": "",
                "entType": "其他有限责任公司",
                "entIndustry": "文化、体育和娱乐业",
                "registerDate": "2018-10-31",
                "updatedDate": "2025-02-13 15:03:02",
                "pushCrmDate": null,
                "judgeReasonLabel": "-"
            },
            {
                "entId": 10432447,
                "entName": "_--_5oj79sy7F_--_北京铭***********_--_",
                "oldName": [
                    "_--_5RWw8WMVY_--_北京博*************_--_",
                    "_--_5dkQCuG6G_--_北京博***********_--_",
                    "_--_5tvvffGtt_--_北京铭**********_--_"
                ],
                "judgeType": 0,
                "dataFrom": null,
                "judgeReason": 0,
                "entStatus": "在营（开业）企业",
                "staffSize": "-",
                "jobCount": null,
                "financingStage": "战略融资",
                "workAddress": "",
                "cityName": "",
                "entType": "有限责任公司(自然人投资或控股)",
                "entIndustry": "租赁和商务服务业",
                "registerDate": "2014-10-10",
                "updatedDate": "2025-02-12 20:48:15",
                "pushCrmDate": null,
                "judgeReasonLabel": "-"
            },
            {
                "entId": 10432446,
                "entName": "_--_5BURMPKIb_--_金账本************_--_",
                "oldName": [],
                "judgeType": 0,
                "dataFrom": null,
                "judgeReason": 0,
                "entStatus": "在营（开业）企业",
                "staffSize": "-",
                "jobCount": null,
                "financingStage": null,
                "workAddress": "",
                "cityName": "",
                "entType": "有限责任公司(自然人投资或控股)",
                "entIndustry": "租赁和商务服务业",
                "registerDate": "2019-12-24",
                "updatedDate": "2025-02-12 17:25:24",
                "pushCrmDate": null,
                "judgeReasonLabel": "-"
            },
            {
                "entId": 10432445,
                "entName": "_--_5nQqmySlm_--_南昌昌*********_--_",
                "oldName": [],
                "judgeType": 0,
                "dataFrom": null,
                "judgeReason": 0,
                "entStatus": "在营（开业）企业",
                "staffSize": "0人",
                "jobCount": null,
                "financingStage": null,
                "workAddress": "",
                "cityName": "",
                "entType": "有限责任公司自然人投资或控股",
                "entIndustry": "租赁和商务服务业",
                "registerDate": "2022-11-23",
                "updatedDate": "2025-02-12 16:15:18",
                "pushCrmDate": null,
                "judgeReasonLabel": "-"
            },
            {
                "entId": 10432443,
                "entName": "_--_5MYymKdAR_--_北京众***********_--_",
                "oldName": [],
                "judgeType": 0,
                "dataFrom": null,
                "judgeReason": 0,
                "entStatus": "在营（开业）企业",
                "staffSize": "-",
                "jobCount": null,
                "financingStage": null,
                "workAddress": "",
                "cityName": "",
                "entType": "有限责任公司(自然人投资或控股)",
                "entIndustry": "科学研究和技术服务业",
                "registerDate": "2024-06-18",
                "updatedDate": "2025-02-12 16:14:20",
                "pushCrmDate": null,
                "judgeReasonLabel": "-"
            },
            {
                "entId": 10432442,
                "entName": "_--_5LWDWTbC4_--_北京视*********_--_",
                "oldName": [],
                "judgeType": 0,
                "dataFrom": null,
                "judgeReason": 0,
                "entStatus": "在营（开业）企业",
                "staffSize": "-",
                "jobCount": null,
                "financingStage": null,
                "workAddress": "",
                "cityName": "",
                "entType": "有限责任公司(自然人投资或控股)",
                "entIndustry": "科学研究和技术服务业",
                "registerDate": "2020-05-18",
                "updatedDate": "2025-02-12 16:13:46",
                "pushCrmDate": null,
                "judgeReasonLabel": "-"
            },
            {
                "entId": 10432441,
                "entName": "_--_5WqnD9fv2_--_北京通***********_--_",
                "oldName": [],
                "judgeType": 0,
                "dataFrom": null,
                "judgeReason": 0,
                "entStatus": "在营（开业）企业",
                "staffSize": "-",
                "jobCount": null,
                "financingStage": null,
                "workAddress": "",
                "cityName": "",
                "entType": "有限责任公司（自然人独资）",
                "entIndustry": "租赁和商务服务业",
                "registerDate": "2021-03-29",
                "updatedDate": "2025-02-12 16:02:08",
                "pushCrmDate": null,
                "judgeReasonLabel": "-"
            },
            {
                "entId": 10432440,
                "entName": "_--_5h2DYVH5s_--_北京利***********_--_",
                "oldName": [],
                "judgeType": 0,
                "dataFrom": null,
                "judgeReason": 0,
                "entStatus": "在营（开业）企业",
                "staffSize": "-",
                "jobCount": null,
                "financingStage": null,
                "workAddress": "",
                "cityName": "",
                "entType": "有限责任公司(自然人投资或控股)",
                "entIndustry": "租赁和商务服务业",
                "registerDate": "2021-09-26",
                "updatedDate": "2025-02-12 16:02:01",
                "pushCrmDate": null,
                "judgeReasonLabel": "-"
            },
            {
                "entId": 10432439,
                "entName": "_--_54Bft9pc7_--_北京商*********_--_",
                "oldName": [],
                "judgeType": 0,
                "dataFrom": null,
                "judgeReason": 0,
                "entStatus": "在营（开业）企业",
                "staffSize": "-",
                "jobCount": null,
                "financingStage": null,
                "workAddress": "",
                "cityName": "",
                "entType": "有限责任公司(自然人独资)",
                "entIndustry": "批发和零售业",
                "registerDate": "2017-03-29",
                "updatedDate": "2025-02-12 15:57:57",
                "pushCrmDate": null,
                "judgeReasonLabel": "-"
            },
            {
                "entId": 10432438,
                "entName": "_--_5ZADl9qcy_--_北京赛***********_--_",
                "oldName": [],
                "judgeType": 0,
                "dataFrom": null,
                "judgeReason": 0,
                "entStatus": "在营（开业）企业",
                "staffSize": "-",
                "jobCount": null,
                "financingStage": null,
                "workAddress": "",
                "cityName": "",
                "entType": "有限责任公司(自然人投资或控股)",
                "entIndustry": "科学研究和技术服务业",
                "registerDate": "2023-09-14",
                "updatedDate": "2025-02-12 15:57:53",
                "pushCrmDate": null,
                "judgeReasonLabel": "-"
            },
            {
                "entId": 10432437,
                "entName": "_--_5QgVTHLk9_--_云南一**********_--_",
                "oldName": [],
                "judgeType": 0,
                "dataFrom": null,
                "judgeReason": 0,
                "entStatus": "在营（开业）企业",
                "staffSize": "-",
                "jobCount": null,
                "financingStage": null,
                "workAddress": "",
                "cityName": "",
                "entType": "有限责任公司(自然人独资)",
                "entIndustry": "科学研究和技术服务业",
                "registerDate": "2022-12-06",
                "updatedDate": "2025-02-12 15:57:49",
                "pushCrmDate": null,
                "judgeReasonLabel": "-"
            },
            {
                "entId": 10432436,
                "entName": "_--_5uh97sjYS_--_蜂鸟互********_--_",
                "oldName": [
                    "_--_5it5rTqCL_--_江西蜂**********_--_"
                ],
                "judgeType": 0,
                "dataFrom": null,
                "judgeReason": 0,
                "entStatus": "在营（开业）企业",
                "staffSize": "-",
                "jobCount": null,
                "financingStage": "天使轮",
                "workAddress": "",
                "cityName": "",
                "entType": "有限责任公司(港澳台法人独资)",
                "entIndustry": "科学研究和技术服务业",
                "registerDate": "2018-02-07",
                "updatedDate": "2025-02-12 15:57:44",
                "pushCrmDate": null,
                "judgeReasonLabel": "-"
            },
            {
                "entId": 10432435,
                "entName": "_--_59t2m3iBx_--_北京京************_--_",
                "oldName": [
                    "_--_5iWP45oJW_--_北京紫*************_--_"
                ],
                "judgeType": 0,
                "dataFrom": null,
                "judgeReason": 0,
                "entStatus": "在营（开业）企业",
                "staffSize": "-",
                "jobCount": null,
                "financingStage": null,
                "workAddress": "",
                "cityName": "",
                "entType": "有限责任公司(自然人投资或控股)",
                "entIndustry": "租赁和商务服务业",
                "registerDate": "2022-09-18",
                "updatedDate": "2025-02-12 15:57:36",
                "pushCrmDate": null,
                "judgeReasonLabel": "-"
            },
            {
                "entId": 10432434,
                "entName": "_--_5x0Yn3Mbo_--_北京晟*********_--_",
                "oldName": [
                    "_--_55QGGT5op_--_天宏阳**************_--_",
                    "_--_5OCWCbW6S_--_天宏晟***********_--_"
                ],
                "judgeType": 0,
                "dataFrom": null,
                "judgeReason": 0,
                "entStatus": "在营（开业）企业",
                "staffSize": "-",
                "jobCount": null,
                "financingStage": null,
                "workAddress": "",
                "cityName": "",
                "entType": "其他有限责任公司",
                "entIndustry": "科学研究和技术服务业",
                "registerDate": "2014-04-08",
                "updatedDate": "2025-02-12 15:57:27",
                "pushCrmDate": "2022-06-29 16:03:57",
                "judgeReasonLabel": "-"
            },
            {
                "entId": 10432433,
                "entName": "_--_5eOLnIXtT_--_北京极***********_--_",
                "oldName": [],
                "judgeType": 0,
                "dataFrom": null,
                "judgeReason": 0,
                "entStatus": "在营（开业）企业",
                "staffSize": "-",
                "jobCount": null,
                "financingStage": null,
                "workAddress": "",
                "cityName": "",
                "entType": "有限责任公司(自然人独资)",
                "entIndustry": "科学研究和技术服务业",
                "registerDate": "2023-04-03",
                "updatedDate": "2025-02-08 11:06:47",
                "pushCrmDate": null,
                "judgeReasonLabel": "-"
            }
        ],
        "totalPages": 12
    }
}
    '''

    html_content = """
<html lang="en"><head><style type="text/css">
.anticon {
  display: inline-block;
  color: inherit;
  font-style: normal;
  line-height: 0;
  text-align: center;
  text-transform: none;
  vertical-align: -0.125em;
  text-rendering: optimizeLegibility;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

.anticon > * {
  line-height: 1;
}

.anticon svg {
  display: inline-block;
}

.anticon::before {
  display: none;
}

.anticon .anticon-icon {
  display: block;
}

.anticon[tabindex] {
  cursor: pointer;
}

.anticon-spin::before,
.anticon-spin {
  display: inline-block;
  -webkit-animation: loadingCircle 1s infinite linear;
  animation: loadingCircle 1s infinite linear;
}

@-webkit-keyframes loadingCircle {
  100% {
    -webkit-transform: rotate(360deg);
    transform: rotate(360deg);
  }
}

@keyframes loadingCircle {
  100% {
    -webkit-transform: rotate(360deg);
    transform: rotate(360deg);
  }
}
</style><style type="text/css">
.anticon {
  display: inline-block;
  color: inherit;
  font-style: normal;
  line-height: 0;
  text-align: center;
  text-transform: none;
  vertical-align: -0.125em;
  text-rendering: optimizeLegibility;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

.anticon > * {
  line-height: 1;
}

.anticon svg {
  display: inline-block;
}

.anticon::before {
  display: none;
}

.anticon .anticon-icon {
  display: block;
}

.anticon[tabindex] {
  cursor: pointer;
}

.anticon-spin::before,
.anticon-spin {
  display: inline-block;
  -webkit-animation: loadingCircle 1s infinite linear;
  animation: loadingCircle 1s infinite linear;
}

@-webkit-keyframes loadingCircle {
  100% {
    -webkit-transform: rotate(360deg);
    transform: rotate(360deg);
  }
}

@keyframes loadingCircle {
  100% {
    -webkit-transform: rotate(360deg);
    transform: rotate(360deg);
  }
}
</style><style data-vc-order="prepend" vc-icon-key="@ant-design-vue-icons">
.anticon {
  display: inline-block;
  color: inherit;
  font-style: normal;
  line-height: 0;
  text-align: center;
  text-transform: none;
  vertical-align: -0.125em;
  text-rendering: optimizeLegibility;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

.anticon > * {
  line-height: 1;
}

.anticon svg {
  display: inline-block;
}

.anticon::before {
  display: none;
}

.anticon .anticon-icon {
  display: block;
}

.anticon[tabindex] {
  cursor: pointer;
}

.anticon-spin::before,
.anticon-spin {
  display: inline-block;
  -webkit-animation: loadingCircle 1s infinite linear;
  animation: loadingCircle 1s infinite linear;
}

@-webkit-keyframes loadingCircle {
  100% {
    -webkit-transform: rotate(360deg);
    transform: rotate(360deg);
  }
}

@keyframes loadingCircle {
  100% {
    -webkit-transform: rotate(360deg);
    transform: rotate(360deg);
  }
}
</style>
    <script>
(function(){
    
var env = location.host.indexOf("dev") === 0 ? "dev" : location.host.indexOf("test") === 0 ? "test" : location.host.indexOf("pre") === 0 ? "pre" : "prod"
if(location.host.indexOf("localhost")===0 || location.host.indexOf("local-")===0) env="dev"
var envPrefix = env === "prod" ? "" : env === "dev" ? "test-" : env + "-"
    var sdkurl = "//" + envPrefix + "data-security.edianzu.cn/fed-encryptor-sdk/encryptor.sdk.umd.js"
    document.write("<script type=\"text/javascript\" src=\"" + sdkurl + "\"><\/script>")
})()</script><script type="text/javascript" src="//test-data-security.edianzu.cn/fed-encryptor-sdk/encryptor.sdk.umd.js"></script>
    <script>
(function(){
    if(window.EncryptorController){
        
var env = location.host.indexOf("dev") === 0 ? "dev" : location.host.indexOf("test") === 0 ? "test" : location.host.indexOf("pre") === 0 ? "pre" : "prod"
if(location.host.indexOf("localhost")===0 || location.host.indexOf("local-")===0) env="dev"
var envPrefix = env === "prod" ? "" : env === "dev" ? "test-" : env + "-"
        window.EncryptorController.analysisObserver(env==="prod"?undefined:env)
    }
})()</script>

    <meta charset="UTF-8">
    <!-- <link rel="icon" href="/favicon.ico" /> -->
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>企业情报系统</title>
    <script type="module" crossorigin="" src="/static/js/index-1b097873.js"></script>
    <link rel="modulepreload" crossorigin="" href="/static/js/vlib-b8c25c04.js">
    <link rel="modulepreload" crossorigin="" href="/static/js/ant-4b228560.js">
    <link rel="modulepreload" crossorigin="" href="/static/js/fedAtom-5edfe427.js">
    <link rel="modulepreload" crossorigin="" href="/static/js/fedRender-03c0b4e3.js">
    <link rel="stylesheet" href="/static/assets/index.3db1bbc7.css">
  <style id="smooth-dnd-style-definitions" type="text/css">.smooth-dnd-container{position:relative;min-height:30px;min-width:30px;}.smooth-dnd-container.horizontal{display:table;}.smooth-dnd-container.horizontal > .smooth-dnd-stretcher-element{display:inline-block;}.smooth-dnd-container.horizontal > .smooth-dnd-draggable-wrapper{height:100%;display:table-cell;vertical-align:top;}.smooth-dnd-container.vertical > .smooth-dnd-draggable-wrapper{overflow:hidden;display:block;}.smooth-dnd-draggable-wrapper{box-sizing:border-box;}.smooth-dnd-draggable-wrapper.horizontal{height:100%;display:table-cell;vertical-align:top;}.smooth-dnd-draggable-wrapper.vertical{overflow:hidden;display:block;}.smooth-dnd-draggable-wrapper.animated{transition:transform ease;}.smooth-dnd-ghost{box-sizing:border-box;}.smooth-dnd-ghost.animated{transition:all ease-in-out;}.smooth-dnd-ghost *{pointer-events:none;}.smooth-dnd-disable-touch-action *{touch-action:none;-ms-touch-action:none;}.smooth-dnd-no-user-select{-webkit-touch-callout:none;-webkit-user-select:none;-khtml-user-select:none;-moz-user-select:none;-ms-user-select:none;user-select:none;}.smooth-dnd-drop-preview-inner-class{flex:1;}.smooth-dnd-container.horizontal > .smooth-dnd-drop-preview-constant-class{height:100%;overflow:hidden;display:table-cell;vertical-align:top;}.smooth-dnd-container.vertical > .smooth-dnd-drop-preview-constant-class{overflow:hidden;display:block;width:100%;}.smooth-dnd-drop-preview-flex-container-class{width:100%;height:100%;display:flex;justify-content:stretch;align-items:stretch;}.smooth-dnd-drop-preview-default-class{background-color:rgba(150, 150, 150, 0.1);border:1px solid #ccc;}</style><link rel="modulepreload" as="script" crossorigin="" href="/static/js/index-b04a7964.js"><link rel="modulepreload" as="script" crossorigin="" href="/static/js/index-036bcdb1.js"><link rel="stylesheet" href="/static/assets/index.75e7d684.css"><link rel="modulepreload" as="script" crossorigin="" href="/static/js/index-5133f1c5.js"><link rel="modulepreload" as="script" crossorigin="" href="/static/js/page-1-1b7fe408.js"><link rel="modulepreload" as="script" crossorigin="" href="/static/js/common-75658954.js"><link rel="modulepreload" as="script" crossorigin="" href="/static/js/index-d6997676.js"><link rel="modulepreload" as="script" crossorigin="" href="/static/js/utils-c1fabd80.js"><link rel="modulepreload" as="script" crossorigin="" href="/static/js/push-components-40163e03.js"><link rel="modulepreload" as="script" crossorigin="" href="/static/js/usePubSub-8023752b.js"><link rel="modulepreload" as="script" crossorigin="" href="/static/js/upload-components-005cecf6.js"><link rel="stylesheet" href="/static/assets/upload-components.93a44ca4.css"><style data-id="immersive-translate-input-injected-css">.immersive-translate-input {
  position: absolute;
  top: 0;
  right: 0;
  left: 0;
  bottom: 0;
  z-index: 2147483647;
  display: flex;
  justify-content: center;
  align-items: center;
}
.immersive-translate-attach-loading::after {
  content: " ";

  --loading-color: #f78fb6;
  width: 6px;
  height: 6px;
  border-radius: 50%;
  display: block;
  margin: 12px auto;
  position: relative;
  color: white;
  left: -100px;
  box-sizing: border-box;
  animation: immersiveTranslateShadowRolling 1.5s linear infinite;

  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-2000%, -50%);
  z-index: 100;
}

.immersive-translate-loading-spinner {
  vertical-align: middle !important;
  width: 10px !important;
  height: 10px !important;
  display: inline-block !important;
  margin: 0 4px !important;
  border: 2px rgba(221, 244, 255, 0.6) solid !important;
  border-top: 2px rgba(0, 0, 0, 0.375) solid !important;
  border-left: 2px rgba(0, 0, 0, 0.375) solid !important;
  border-radius: 50% !important;
  padding: 0 !important;
  -webkit-animation: immersive-translate-loading-animation 0.6s infinite linear !important;
  animation: immersive-translate-loading-animation 0.6s infinite linear !important;
}

@-webkit-keyframes immersive-translate-loading-animation {
  from {
    -webkit-transform: rotate(0deg);
  }

  to {
    -webkit-transform: rotate(359deg);
  }
}

@keyframes immersive-translate-loading-animation {
  from {
    transform: rotate(0deg);
  }

  to {
    transform: rotate(359deg);
  }
}

.immersive-translate-input-loading {
  --loading-color: #f78fb6;
  width: 6px;
  height: 6px;
  border-radius: 50%;
  display: block;
  margin: 12px auto;
  position: relative;
  color: white;
  left: -100px;
  box-sizing: border-box;
  animation: immersiveTranslateShadowRolling 1.5s linear infinite;
}

@keyframes immersiveTranslateShadowRolling {
  0% {
    box-shadow: 0px 0 rgba(255, 255, 255, 0), 0px 0 rgba(255, 255, 255, 0),
      0px 0 rgba(255, 255, 255, 0), 0px 0 rgba(255, 255, 255, 0);
  }

  12% {
    box-shadow: 100px 0 var(--loading-color), 0px 0 rgba(255, 255, 255, 0),
      0px 0 rgba(255, 255, 255, 0), 0px 0 rgba(255, 255, 255, 0);
  }

  25% {
    box-shadow: 110px 0 var(--loading-color), 100px 0 var(--loading-color),
      0px 0 rgba(255, 255, 255, 0), 0px 0 rgba(255, 255, 255, 0);
  }

  36% {
    box-shadow: 120px 0 var(--loading-color), 110px 0 var(--loading-color),
      100px 0 var(--loading-color), 0px 0 rgba(255, 255, 255, 0);
  }

  50% {
    box-shadow: 130px 0 var(--loading-color), 120px 0 var(--loading-color),
      110px 0 var(--loading-color), 100px 0 var(--loading-color);
  }

  62% {
    box-shadow: 200px 0 rgba(255, 255, 255, 0), 130px 0 var(--loading-color),
      120px 0 var(--loading-color), 110px 0 var(--loading-color);
  }

  75% {
    box-shadow: 200px 0 rgba(255, 255, 255, 0), 200px 0 rgba(255, 255, 255, 0),
      130px 0 var(--loading-color), 120px 0 var(--loading-color);
  }

  87% {
    box-shadow: 200px 0 rgba(255, 255, 255, 0), 200px 0 rgba(255, 255, 255, 0),
      200px 0 rgba(255, 255, 255, 0), 130px 0 var(--loading-color);
  }

  100% {
    box-shadow: 200px 0 rgba(255, 255, 255, 0), 200px 0 rgba(255, 255, 255, 0),
      200px 0 rgba(255, 255, 255, 0), 200px 0 rgba(255, 255, 255, 0);
  }
}

.immersive-translate-toast {
  display: flex;
  position: fixed;
  z-index: 2147483647;
  left: 0;
  right: 0;
  top: 1%;
  width: fit-content;
  padding: 12px 20px;
  margin: auto;
  overflow: auto;
  background: #fef6f9;
  box-shadow: 0px 4px 10px 0px rgba(0, 10, 30, 0.06);
  font-size: 15px;
  border-radius: 8px;
  color: #333;
}

.immersive-translate-toast-content {
  display: flex;
  flex-direction: row;
  align-items: center;
}

.immersive-translate-toast-hidden {
  margin: 0 20px 0 72px;
  text-decoration: underline;
  cursor: pointer;
}

.immersive-translate-toast-close {
  color: #666666;
  font-size: 20px;
  font-weight: bold;
  padding: 0 10px;
  cursor: pointer;
}

@media screen and (max-width: 768px) {
  .immersive-translate-toast {
    top: 0;
    padding: 12px 0px 0 10px;
  }
  .immersive-translate-toast-content {
    flex-direction: column;
    text-align: center;
  }
  .immersive-translate-toast-hidden {
    margin: 10px auto;
  }
}

.immersive-translate-modal {
  display: none;
  position: fixed;
  z-index: 2147483647;
  left: 0;
  top: 0;
  width: 100%;
  height: 100%;
  overflow: auto;
  background-color: rgb(0, 0, 0);
  background-color: rgba(0, 0, 0, 0.4);
  font-size: 15px;
}

.immersive-translate-modal-content {
  background-color: #fefefe;
  margin: 10% auto;
  padding: 40px 24px 24px;
  border: 1px solid #888;
  border-radius: 10px;
  width: 80%;
  max-width: 270px;
  font-family: system-ui, -apple-system, "Segoe UI", "Roboto", "Ubuntu",
    "Cantarell", "Noto Sans", sans-serif, "Apple Color Emoji", "Segoe UI Emoji",
    "Segoe UI Symbol", "Noto Color Emoji";
  position: relative;
}

@media screen and (max-width: 768px) {
  .immersive-translate-modal-content {
    margin: 50% auto !important;
  }
}

.immersive-translate-modal .immersive-translate-modal-content-in-input {
  max-width: 500px;
}
.immersive-translate-modal-content-in-input .immersive-translate-modal-body {
  text-align: left;
  max-height: unset;
}

.immersive-translate-modal-title {
  text-align: center;
  font-size: 16px;
  font-weight: 700;
  color: #333333;
}

.immersive-translate-modal-body {
  text-align: center;
  font-size: 14px;
  font-weight: 400;
  color: #333333;
  word-break: break-all;
  margin-top: 24px;
}

@media screen and (max-width: 768px) {
  .immersive-translate-modal-body {
    max-height: 250px;
    overflow-y: auto;
  }
}

.immersive-translate-close {
  color: #666666;
  position: absolute;
  right: 16px;
  top: 16px;
  font-size: 20px;
  font-weight: bold;
}

.immersive-translate-close:hover,
.immersive-translate-close:focus {
  color: black;
  text-decoration: none;
  cursor: pointer;
}

.immersive-translate-modal-footer {
  display: flex;
  justify-content: center;
  flex-wrap: wrap;
  margin-top: 24px;
}

.immersive-translate-btn {
  width: fit-content;
  color: #fff;
  background-color: #ea4c89;
  border: none;
  font-size: 16px;
  margin: 0 8px;
  padding: 9px 30px;
  border-radius: 5px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: background-color 0.3s ease;
}

.immersive-translate-btn:hover {
  background-color: #f082ac;
}
.immersive-translate-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}
.immersive-translate-btn:disabled:hover {
  background-color: #ea4c89;
}

.immersive-translate-cancel-btn {
  /* gray color */
  background-color: rgb(89, 107, 120);
}

.immersive-translate-cancel-btn:hover {
  background-color: hsl(205, 20%, 32%);
}

.immersive-translate-action-btn {
  background-color: transparent;
  color: #ea4c89;
  border: 1px solid #ea4c89;
}

.immersive-translate-btn svg {
  margin-right: 5px;
}

.immersive-translate-link {
  cursor: pointer;
  user-select: none;
  -webkit-user-drag: none;
  text-decoration: none;
  color: #007bff;
  -webkit-tap-highlight-color: rgba(0, 0, 0, 0.1);
}

.immersive-translate-primary-link {
  cursor: pointer;
  user-select: none;
  -webkit-user-drag: none;
  text-decoration: none;
  color: #ea4c89;
  -webkit-tap-highlight-color: rgba(0, 0, 0, 0.1);
}

.immersive-translate-modal input[type="radio"] {
  margin: 0 6px;
  cursor: pointer;
}

.immersive-translate-modal label {
  cursor: pointer;
}

.immersive-translate-close-action {
  position: absolute;
  top: 2px;
  right: 0px;
  cursor: pointer;
}

.imt-image-status {
  background-color: rgba(0, 0, 0, 0.5) !important;
  display: flex !important;
  flex-direction: column !important;
  align-items: center !important;
  justify-content: center !important;
  border-radius: 16px !important;
}
.imt-image-status img,
.imt-image-status svg,
.imt-img-loading {
  width: 28px !important;
  height: 28px !important;
  margin: 0 0 8px 0 !important;
  min-height: 28px !important;
  min-width: 28px !important;
  position: relative !important;
}
.imt-img-loading {
  background-image: url("data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAADgAAAA4CAMAAACfWMssAAAAtFBMVEUAAAD////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////oK74hAAAAPHRSTlMABBMIDyQXHwyBfFdDMSw+OjXCb+5RG51IvV/k0rOqlGRM6KKMhdvNyZBz9MaupmxpWyj437iYd/yJVNZeuUC7AAACt0lEQVRIx53T2XKiUBCA4QYOiyCbiAsuuGBcYtxiYtT3f6/pbqoYHVFO5r+iivpo6DpAWYpqeoFfr9f90DsYAuRSWkFnPO50OgR9PwiCUFcl2GEcx+N/YBh6pvKaefHlUgZd1zVe0NbYcQjGBfzrPE8Xz8aF+71D8gG6DHFPpc4a7xFiCDuhaWgKgGIJQ3d5IMGDrpS4S5KgpIm+en9f6PlAhKby4JwEIxlYJV9h5k5nee9GoxHJ2IDSNB0dwdad1NAxDJ/uXDHYmebdk4PdbkS58CIVHdYSUHTYYRWOJblWSyu2lmy3KNFVJNBhxcuGW4YBVCbYGRZwIooipHsNqjM4FbgOQqQqSKQQU9V8xmi1QlgHqQQ6DDBvRUVCDirs+EzGDGOQTCATgtYTnbCVLgsVgRE0T1QE0qHCFAht2z6dLvJQs3Lo2FQoDxWNUiBhaP4eRgwNkI+dAjVOA/kUrIDwf3CG8NfNOE0eiFotSuo+rBiq8tD9oY4Qzc6YJw99hl1wzpQvD7ef2M8QgnOGJfJw+EltQc+oX2yn907QB22WZcvlUpd143dqQu+8pCJZuGE4xCuPXJqqcs5sNpsI93Rmzym1k4Npk+oD1SH3/a3LOK/JpUBpWfqNySxWzCfNCUITuDG5dtuphrUJ1myeIE9bIsPiKrfqTai5WZxbhtNphYx6GEIHihyGFTI69lje/rxajdh0s0msZ0zYxyPLhYCb1CyHm9Qsd2H37Y3lugVwL9kNh8Ot8cha6fUNQ8nuXi5z9/ExsAO4zQrb/ev1yrCB7lGyQzgYDGuxq1toDN/JGvN+HyWNHKB7zEoK+PX11e12G431erGYzwmytAWU56fkMHY5JJnDRR2eZji3AwtIcrEV8Cojat/BdQ7XOwGV1e1hDjGGjXbdArm8uJZtCH5MbcctVX8A1WpqumJHwckAAAAASUVORK5CYII=");
  background-size: 28px 28px;
  animation: image-loading-rotate 1s linear infinite !important;
}

.imt-image-status span {
  color: var(--bg-2, #fff) !important;
  font-size: 14px !important;
  line-height: 14px !important;
  font-weight: 500 !important;
  font-family: "PingFang SC", Arial, sans-serif !important;
}

@keyframes image-loading-rotate {
  from {
    transform: rotate(360deg);
  }
  to {
    transform: rotate(0deg);
  }
}
</style></head>
  <body><script src="https://retcode.alicdn.com/retcode/bl.js" crossorigin=""></script>
    <script>
      !(function(c,b,d,a){c[a]||(c[a]={});c[a].config=
        {
          pid:"cq6a3qn5j7@7ddb156f1244e83",
          appType:"web",
          imgUrl:"https://arms-retcode.aliyuncs.com/r.png?",
          sendResource:true,
          enableLinkTrace:true,
          behavior:true
        };
      with(b)with(body)with(insertBefore(createElement("script"),firstChild))setAttribute("crossorigin","",src=d)
      })(window,document,"https://retcode.alicdn.com/retcode/bl.js","__bl");
    </script>
    <div id="app" data-v-app=""><section class="ant-layout ant-layout-has-sider ant-pro-basicLayout"><aside class="ant-layout-sider ant-layout-sider-light ant-layout-sider-collapsed ant-pro-sider-menu-sider light" style="flex: 0 0 80px; max-width: 80px; min-width: 80px; width: 80px;"><div class="ant-layout-sider-children"><div class="ant-pro-sider-menu-logo light " style="width: 81px; height: 49px;"><a class="router-link-active"><img src="data:image/svg+xml;base64,PD94bWwgdmVyc2lvbj0iMS4wIiBlbmNvZGluZz0iVVRGLTgiPz4KPHN2ZyB3aWR0aD0iMzBweCIgaGVpZ2h0PSIzMHB4IiB2aWV3Qm94PSIwIDAgMzAgMzAiIHZlcnNpb249IjEuMSIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIiB4bWxuczp4bGluaz0iaHR0cDovL3d3dy53My5vcmcvMTk5OS94bGluayI+CiAgICA8dGl0bGU+bG9nbzwvdGl0bGU+CiAgICA8ZGVmcz4KICAgICAgICA8cGF0aCBkPSJNNS4yNTA1NTY2NywwIEw1LjEwOTUzMjM5LDAgTDMuNzc5MzQ0NzEsMCBMMy43Nzc4NjAyNSwwLjAwMDMxNzgwMjIyMSBDMS43MDcxMzYwNCwwLjAwMTY5NDk0NTE4IDAuMDI2OTMyNDU2OCwxLjY2NjY2MDc4IDAuMDAxOTA4NTk5MywzLjcyOTgzMjggTDAuMDAxOTA4NTk5MywzLjcyOTgzMjggQzAuMDAxMjcyMzk5NTMsMy43NDUxOTMyNCAwLDMuNzYwNTUzNjggMCwzLjc3NjAyMDA2IEwwLDMuNzc2MDIwMDYgTDAsMjYuMTk1Mzc3NyBDMCwyNi44NDY5NzgyIDAuMTY1NTE3OTczLDI3LjQ1OTU5NSAwLjQ1NjI2MTI2NiwyNy45OTQxMzgzIEwwLjQ1NjI2MTI2NiwyNy45OTQxMzgzIEMwLjQ1NjQ3MzMzMywyNy45OTQ4Nzk5IDAuNDU2Njg1Mzk5LDI3Ljk5NTE5NzcgMC40NTY2ODUzOTksMjcuOTk1MTk3NyBMMC40NTY2ODUzOTksMjcuOTk1MTk3NyBDMC40ODI1NTc1MjMsMjguMDQyNDQ0MyAwLjUwOTI3NzkxMywyOC4wODg0MTk2IDAuNTM2NjM0NTAzLDI4LjEzNDA3NzIgTDAuNTM2NjM0NTAzLDI4LjEzNDA3NzIgQzAuNTQwNzY5ODAyLDI4LjE0MTA2ODkgMC41NDQ1ODcsMjguMTQ4MTY2NSAwLjU0ODgyODMzMiwyOC4xNTUwNTIyIEwwLjU0ODgyODMzMiwyOC4xNTUwNTIyIEMwLjU3MzEwOTk1NywyOC4xOTQ2NzE1IDAuNTk4NTU3OTQ3LDI4LjIzMzU0OTMgMC42MjQyMTgwMDQsMjguMjcyMzIxMiBMMC42MjQyMTgwMDQsMjguMjcyMzIxMiBDMC42MzI0ODg2MDEsMjguMjg0NzE1NSAwLjY0MDEyMjk5OSwyOC4yOTczMjE2IDAuNjQ4NDk5NjI5LDI4LjMwOTYxIEwwLjY0ODQ5OTYyOSwyOC4zMDk2MSBDMC42NzE1MDg4NTQsMjguMzQzNzIwOCAwLjY5NTQ3MjM3OCwyOC4zNzY1NjAzIDAuNzE5NDM1OTAzLDI4LjQwOTYxMTggTDAuNzE5NDM1OTAzLDI4LjQwOTYxMTggQzAuNzMxMzExNjMyLDI4LjQyNTkyNTYgMC43NDI2NTcxOTQsMjguNDQyNzY5MSAwLjc1NDg1MTAyMywyOC40NTg4NzExIEwwLjc1NDg1MTAyMywyOC40NTg4NzExIEMwLjc3Njc5OTkxNSwyOC40ODgwMDMgMC43OTk1OTcwNzMsMjguNTE2NDk5MiAwLjgyMjM5NDIzMiwyOC41NDQ3ODM2IEwwLjgyMjM5NDIzMiwyOC41NDQ3ODM2IEMwLjgzNzY2MzAyNiwyOC41NjQxNjk2IDAuODUyNzE5NzU0LDI4LjU4MzY2MTQgMC44Njg0MTI2ODIsMjguNjAyNzI5NiBMMC44Njg0MTI2ODIsMjguNjAyNzI5NiBDMC44ODkzMDEyNDEsMjguNjI3OTQxOSAwLjkxMTAzODA2NiwyOC42NTIwOTQ4IDAuOTMyODgwOTI1LDI4LjY3Njc3NzUgTDAuOTMyODgwOTI1LDI4LjY3Njc3NzUgQzAuOTUxNDM2NzUxLDI4LjY5ODA3MDIgMC45Njk2NzQ0NzgsMjguNzE5Nzg2NyAwLjk4ODQ0MjM3MSwyOC43NDA2NTU3IEwwLjk4ODQ0MjM3MSwyOC43NDA2NTU3IEMxLjAwOTAxMjgzLDI4Ljc2MzExMzggMS4wMzAzMjU1MiwyOC43ODQ1MTI0IDEuMDUxMzIwMTEsMjguODA2MzM0OSBMMS4wNTEzMjAxMSwyOC44MDYzMzQ5IEMxLjA3MjMxNDcxLDI4LjgyODM2OTEgMS4wOTMwOTcyMywyOC44NTA2MTUzIDEuMTE0ODM0MDYsMjguODcyMjI1OSBMMS4xMTQ4MzQwNiwyOC44NzIyMjU5IEMxLjExNzE2Njc5LDI4Ljg3NDU1NjQgMS4xMTkzOTM0OSwyOC44NzY5OTI5IDEuMTIxNzI2MjIsMjguODc5MzIzNCBMMS4xMjE3MjYyMiwyOC44NzkzMjM0IEMxLjgwNjgwNzM0LDI5LjU3MDk2NyAyLjc1NzA3NzcyLDMwIDMuODA4MTg1NzcsMzAgTDMuODA4MTg1NzcsMzAgTDI0Ljg5MDU3MzYsMjkuOTcxMzk3OCBMMjYuMjIwNzYxMywyOS45NzEzOTc4IEwyNi4yMjIzNTE4LDI5Ljk3MTM5NzggQzI4LjI5MzA3NiwyOS45Njk5MTQ3IDI5Ljk3MzM4NTYsMjguMzA0OTQ4OSAyOS45OTgzMDM1LDI2LjI0MTg4MjggTDI5Ljk5ODMwMzUsMjYuMjQxODgyOCBDMjkuOTk5MDQ1NywyNi4yMjY0MTY0IDMwLDI2LjIxMTE2MTkgMzAsMjYuMTk1Mzc3NyBMMzAsMjYuMTk1Mzc3NyBMMzAsMy43NzYxMjU5OSBDMzAsMy4xMjQ3MzczNyAyOS44MzQ1ODgxLDIuNTEyMTIwNjIgMjkuNTQzODQ0OCwxLjk3NzI1OTQ5IEwyOS41NDM4NDQ4LDEuOTc3MjU5NDkgQzI5LjU0MzUyNjcsMS45NzY5NDE2OCAyOS41NDMzMTQ2LDEuOTc2NjIzODggMjkuNTQzMzE0NiwxLjk3NjYyMzg4IEwyOS41NDMzMTQ2LDEuOTc2NjIzODggQzI5LjUxNzY1NDUsMS45MjkyNzEzNSAyOS40OTA3MjIxLDEuODgzMTkwMDMgMjkuNDYzNDcxNSwxLjgzNzQyNjUxIEwyOS40NjM0NzE1LDEuODM3NDI2NTEgQzI5LjQ1OTIzMDIsMS44MzA2NDY3MyAyOS40NTU1MTksMS44MjM1NDkxNCAyOS40NTEyNzc3LDEuODE2NTU3NSBMMjkuNDUxMjc3NywxLjgxNjU1NzUgQzI5LjQyNjk5NjEsMS43NzY4MzIyMiAyOS40MDE2NTQxLDEuNzM4MDYwMzUgMjkuMzc1OTk0MSwxLjY5OTI4ODQ4IEwyOS4zNzU5OTQxLDEuNjk5Mjg4NDggQzI5LjM2NzkzNTUsMS42ODY3ODgyNiAyOS4zNjAwODkxLDEuNjc0MTgyMSAyOS4zNTE4MTg1LDEuNjYxODkzNzUgTDI5LjM1MTgxODUsMS42NjE4OTM3NSBDMjkuMzI5MDIxMywxLjYyNzk5NDg0IDI5LjMwNDczOTcsMS41OTUwNDkzNSAyOS4yODA3NzYyLDEuNTYxOTk3OTIgTDI5LjI4MDc3NjIsMS41NjE5OTc5MiBDMjkuMjY5MDA2NSwxLjU0NTU3ODE0IDI5LjI1NzM0MjgsMS41Mjg3MzQ2MiAyOS4yNDUxNDksMS41MTI1MjY3IEwyOS4yNDUxNDksMS41MTI1MjY3IEMyOS4yMjMzMDYxLDEuNDgzNTAwNzcgMjkuMjAwNDAyOSwxLjQ1NTIxNjM3IDI5LjE3NzYwNTgsMS40MjY4MjYwNCBMMjkuMTc3NjA1OCwxLjQyNjgyNjA0IEMyOS4xNjIyMzA5LDEuNDA3NDQwMSAyOS4xNDczODYzLDEuMzg3NzM2MzcgMjkuMTMxNzk5NCwxLjM2ODk4NjAzIEwyOS4xMzE3OTk0LDEuMzY4OTg2MDMgQzI5LjExMDY5ODgsMS4zNDM2Njc3OSAyOS4wODg5NjE5LDEuMzE5NDA4ODkgMjkuMDY3NDM3MiwxLjI5NDcyNjI1IEwyOS4wNjc0MzcyLDEuMjk0NzI2MjUgQzI5LjA0ODc3NTMsMS4yNzMzMjc1NyAyOS4wMzA3NDk3LDEuMjUxOTI4ODggMjkuMDExNDUxNiwxLjIzMDk1Mzk0IEwyOS4wMTE0NTE2LDEuMjMwOTUzOTQgQzI4Ljk5MTMwNTMsMS4yMDg2MDE4NSAyOC45Njk4ODY1LDEuMTg3MjAzMTYgMjguOTQ4Nzg1OSwxLjE2NTM4MDc0IEwyOC45NDg3ODU5LDEuMTY1MzgwNzQgQzI4LjkyNzU3OTMsMS4xNDMxMzQ1OSAyOC45MDcwMDg4LDEuMTIwNzgyNSAyOC44ODUzNzgsMS4wOTkyNzc4OCBMMjguODg1Mzc4LDEuMDk5Mjc3ODggQzI4Ljg4MjkzOTIsMS4wOTY5NDczMyAyOC44ODA4MTg2LDEuMDk0NjE2NzggMjguODc4Mzc5OCwxLjA5MjE4MDMgTDI4Ljg3ODM3OTgsMS4wOTIxODAzIEMyOC4yOTYwNDUsMC41MDQxNDAyNTcgMjcuNTIxNzg5OCwwLjEwNTkzNDA3NCAyNi42NTcwODgzLDAgTDI2LjY1NzA4ODMsMCBMNS4yNTA1NTY2NywwIFoiIGlkPSJwYXRoLTEiPjwvcGF0aD4KICAgIDwvZGVmcz4KICAgIDxnIGlkPSJBbnREZXNpZ24tUHJvLTQuMCIgc3Ryb2tlPSJub25lIiBzdHJva2Utd2lkdGg9IjEiIGZpbGw9Im5vbmUiIGZpbGwtcnVsZT0iZXZlbm9kZCI+CiAgICAgICAgPGcgaWQ9IueUu+advyIgdHJhbnNmb3JtPSJ0cmFuc2xhdGUoLTEwNi4wMDAwMDAsIC01NS4wMDAwMDApIj4KICAgICAgICAgICAgPGcgaWQ9ImxvZ28iIHRyYW5zZm9ybT0idHJhbnNsYXRlKDEwNi4wMDAwMDAsIDU1LjAwMDAwMCkiPgogICAgICAgICAgICAgICAgPG1hc2sgaWQ9Im1hc2stMiIgZmlsbD0id2hpdGUiPgogICAgICAgICAgICAgICAgICAgIDx1c2UgeGxpbms6aHJlZj0iI3BhdGgtMSI+PC91c2U+CiAgICAgICAgICAgICAgICA8L21hc2s+CiAgICAgICAgICAgICAgICA8ZyBpZD0iQ2xpcC0yIj48L2c+CiAgICAgICAgICAgICAgICA8ZyBpZD0i57yW57uELTMiIG1hc2s9InVybCgjbWFzay0yKSI+CiAgICAgICAgICAgICAgICAgICAgPHBhdGggZD0iTTUuMjUwNTU2NjcsMCBMNS4xMDk1MzIzOSwwIEwzLjc3OTM0NDcxLDAgTDMuNzc3ODYwMjUsMC4wMDAzMTc4MDIyMjEgQzEuNzA3MTM2MDQsMC4wMDE2OTQ5NDUxOCAwLjAyNjkzMjQ1NjgsMS42NjY2NjA3OCAwLjAwMTkwODU5OTMsMy43Mjk4MzI4IEwwLjAwMTkwODU5OTMsMy43Mjk4MzI4IEMwLjAwMTI3MjM5OTUzLDMuNzQ1MTkzMjQgMCwzLjc2MDU1MzY4IDAsMy43NzYwMjAwNiBMMCwzLjc3NjAyMDA2IEwwLDI2LjE5NTM3NzcgQzAsMjYuODQ2OTc4MiAwLjE2NTUxNzk3MywyNy40NTk1OTUgMC40NTYyNjEyNjYsMjcuOTk0MTM4MyBMMC40NTYyNjEyNjYsMjcuOTk0MTM4MyBDMC40NTY0NzMzMzMsMjcuOTk0ODc5OSAwLjQ1NjY4NTM5OSwyNy45OTUxOTc3IDAuNDU2Njg1Mzk5LDI3Ljk5NTE5NzcgTDAuNDU2Njg1Mzk5LDI3Ljk5NTE5NzcgQzAuNDgyNTU3NTIzLDI4LjA0MjQ0NDMgMC41MDkyNzc5MTMsMjguMDg4NDE5NiAwLjUzNjYzNDUwMywyOC4xMzQwNzcyIEwwLjUzNjYzNDUwMywyOC4xMzQwNzcyIEMwLjU0MDc2OTgwMiwyOC4xNDEwNjg5IDAuNTQ0NTg3LDI4LjE0ODE2NjUgMC41NDg4MjgzMzIsMjguMTU1MDUyMiBMMC41NDg4MjgzMzIsMjguMTU1MDUyMiBDMC41NzMxMDk5NTcsMjguMTk0NjcxNSAwLjU5ODU1Nzk0NywyOC4yMzM1NDkzIDAuNjI0MjE4MDA0LDI4LjI3MjMyMTIgTDAuNjI0MjE4MDA0LDI4LjI3MjMyMTIgQzAuNjMyNDg4NjAxLDI4LjI4NDcxNTUgMC42NDAxMjI5OTksMjguMjk3MzIxNiAwLjY0ODQ5OTYyOSwyOC4zMDk2MSBMMC42NDg0OTk2MjksMjguMzA5NjEgQzAuNjcxNTA4ODU0LDI4LjM0MzcyMDggMC42OTU0NzIzNzgsMjguMzc2NTYwMyAwLjcxOTQzNTkwMywyOC40MDk2MTE4IEwwLjcxOTQzNTkwMywyOC40MDk2MTE4IEMwLjczMTMxMTYzMiwyOC40MjU5MjU2IDAuNzQyNjU3MTk0LDI4LjQ0Mjc2OTEgMC43NTQ4NTEwMjMsMjguNDU4ODcxMSBMMC43NTQ4NTEwMjMsMjguNDU4ODcxMSBDMC43NzY3OTk5MTUsMjguNDg4MDAzIDAuNzk5NTk3MDczLDI4LjUxNjQ5OTIgMC44MjIzOTQyMzIsMjguNTQ0NzgzNiBMMC44MjIzOTQyMzIsMjguNTQ0NzgzNiBDMC44Mzc2NjMwMjYsMjguNTY0MTY5NiAwLjg1MjcxOTc1NCwyOC41ODM2NjE0IDAuODY4NDEyNjgyLDI4LjYwMjcyOTYgTDAuODY4NDEyNjgyLDI4LjYwMjcyOTYgQzAuODg5MzAxMjQxLDI4LjYyNzk0MTkgMC45MTEwMzgwNjYsMjguNjUyMDk0OCAwLjkzMjg4MDkyNSwyOC42NzY3Nzc1IEwwLjkzMjg4MDkyNSwyOC42NzY3Nzc1IEMwLjk1MTQzNjc1MSwyOC42OTgwNzAyIDAuOTY5Njc0NDc4LDI4LjcxOTc4NjcgMC45ODg0NDIzNzEsMjguNzQwNjU1NyBMMC45ODg0NDIzNzEsMjguNzQwNjU1NyBDMS4wMDkwMTI4MywyOC43NjMxMTM4IDEuMDMwMzI1NTIsMjguNzg0NTEyNCAxLjA1MTMyMDExLDI4LjgwNjMzNDkgTDEuMDUxMzIwMTEsMjguODA2MzM0OSBDMS4wNzIzMTQ3MSwyOC44MjgzNjkxIDEuMDkzMDk3MjMsMjguODUwNjE1MyAxLjExNDgzNDA2LDI4Ljg3MjIyNTkgTDEuMTE0ODM0MDYsMjguODcyMjI1OSBDMS4xMTcxNjY3OSwyOC44NzQ1NTY0IDEuMTE5MzkzNDksMjguODc2OTkyOSAxLjEyMTcyNjIyLDI4Ljg3OTMyMzQgTDEuMTIxNzI2MjIsMjguODc5MzIzNCBDMS44MDY4MDczNCwyOS41NzA5NjcgMi43NTcwNzc3MiwzMCAzLjgwODE4NTc3LDMwIEwzLjgwODE4NTc3LDMwIEwyNC44OTA1NzM2LDI5Ljk3MTM5NzggTDI2LjIyMDc2MTMsMjkuOTcxMzk3OCBMMjYuMjIyMzUxOCwyOS45NzEzOTc4IEMyOC4yOTMwNzYsMjkuOTY5OTE0NyAyOS45NzMzODU2LDI4LjMwNDk0ODkgMjkuOTk4MzAzNSwyNi4yNDE4ODI4IEwyOS45OTgzMDM1LDI2LjI0MTg4MjggQzI5Ljk5OTA0NTcsMjYuMjI2NDE2NCAzMCwyNi4yMTExNjE5IDMwLDI2LjE5NTM3NzcgTDMwLDI2LjE5NTM3NzcgTDMwLDMuNzc2MTI1OTkgQzMwLDMuMTI0NzM3MzcgMjkuODM0NTg4MSwyLjUxMjEyMDYyIDI5LjU0Mzg0NDgsMS45NzcyNTk0OSBMMjkuNTQzODQ0OCwxLjk3NzI1OTQ5IEMyOS41NDM1MjY3LDEuOTc2OTQxNjggMjkuNTQzMzE0NiwxLjk3NjYyMzg4IDI5LjU0MzMxNDYsMS45NzY2MjM4OCBMMjkuNTQzMzE0NiwxLjk3NjYyMzg4IEMyOS41MTc2NTQ1LDEuOTI5MjcxMzUgMjkuNDkwNzIyMSwxLjg4MzE5MDAzIDI5LjQ2MzQ3MTUsMS44Mzc0MjY1MSBMMjkuNDYzNDcxNSwxLjgzNzQyNjUxIEMyOS40NTkyMzAyLDEuODMwNjQ2NzMgMjkuNDU1NTE5LDEuODIzNTQ5MTQgMjkuNDUxMjc3NywxLjgxNjU1NzUgTDI5LjQ1MTI3NzcsMS44MTY1NTc1IEMyOS40MjY5OTYxLDEuNzc2ODMyMjIgMjkuNDAxNjU0MSwxLjczODA2MDM1IDI5LjM3NTk5NDEsMS42OTkyODg0OCBMMjkuMzc1OTk0MSwxLjY5OTI4ODQ4IEMyOS4zNjc5MzU1LDEuNjg2Nzg4MjYgMjkuMzYwMDg5MSwxLjY3NDE4MjEgMjkuMzUxODE4NSwxLjY2MTg5Mzc1IEwyOS4zNTE4MTg1LDEuNjYxODkzNzUgQzI5LjMyOTAyMTMsMS42Mjc5OTQ4NCAyOS4zMDQ3Mzk3LDEuNTk1MDQ5MzUgMjkuMjgwNzc2MiwxLjU2MTk5NzkyIEwyOS4yODA3NzYyLDEuNTYxOTk3OTIgQzI5LjI2OTAwNjUsMS41NDU1NzgxNCAyOS4yNTczNDI4LDEuNTI4NzM0NjIgMjkuMjQ1MTQ5LDEuNTEyNTI2NyBMMjkuMjQ1MTQ5LDEuNTEyNTI2NyBDMjkuMjIzMzA2MSwxLjQ4MzUwMDc3IDI5LjIwMDQwMjksMS40NTUyMTYzNyAyOS4xNzc2MDU4LDEuNDI2ODI2MDQgTDI5LjE3NzYwNTgsMS40MjY4MjYwNCBDMjkuMTYyMjMwOSwxLjQwNzQ0MDEgMjkuMTQ3Mzg2MywxLjM4NzczNjM3IDI5LjEzMTc5OTQsMS4zNjg5ODYwMyBMMjkuMTMxNzk5NCwxLjM2ODk4NjAzIEMyOS4xMTA2OTg4LDEuMzQzNjY3NzkgMjkuMDg4OTYxOSwxLjMxOTQwODg5IDI5LjA2NzQzNzIsMS4yOTQ3MjYyNSBMMjkuMDY3NDM3MiwxLjI5NDcyNjI1IEMyOS4wNDg3NzUzLDEuMjczMzI3NTcgMjkuMDMwNzQ5NywxLjI1MTkyODg4IDI5LjAxMTQ1MTYsMS4yMzA5NTM5NCBMMjkuMDExNDUxNiwxLjIzMDk1Mzk0IEMyOC45OTEzMDUzLDEuMjA4NjAxODUgMjguOTY5ODg2NSwxLjE4NzIwMzE2IDI4Ljk0ODc4NTksMS4xNjUzODA3NCBMMjguOTQ4Nzg1OSwxLjE2NTM4MDc0IEMyOC45Mjc1NzkzLDEuMTQzMTM0NTkgMjguOTA3MDA4OCwxLjEyMDc4MjUgMjguODg1Mzc4LDEuMDk5Mjc3ODggTDI4Ljg4NTM3OCwxLjA5OTI3Nzg4IEMyOC44ODI5MzkyLDEuMDk2OTQ3MzMgMjguODgwODE4NiwxLjA5NDYxNjc4IDI4Ljg3ODM3OTgsMS4wOTIxODAzIEwyOC44NzgzNzk4LDEuMDkyMTgwMyBDMjguMjk2MDQ1LDAuNTA0MTQwMjU3IDI3LjUyMTc4OTgsMC4xMDU5MzQwNzQgMjYuNjU3MDg4MywwIEwyNi42NTcwODgzLDAgTDUuMjUwNTU2NjcsMCBaIiBpZD0iRmlsbC0xIiBmaWxsPSIjMTg5MEZGIj48L3BhdGg+CiAgICAgICAgICAgICAgICAgICAgPHBhdGggZD0iTTIyLjY3ODE5MjksMTguNzg1NjAyNyBDMjEuMjgwNjE3MSwyMS43MjQwNzc2IDE4LjI2MTI1ODUsMjMuNzYwOTU0OCAxNC43NzEyMjI5LDIzLjc1MzQzMDIgQzkuOTY0NzQ4MjksMjMuNzQyODc0OCA2LjA2MzAxNTYxLDE5Ljg2MDg5NDEgNi4wNzM4ODMwNywxNS4wOTk5OTQxIEM2LjA4NDQzMzk5LDEwLjMzOTQwNzUgMTAuMDAzNjgxMiw2LjQ3NDY3MDc3IDE0LjgxMDE1NTksNi40ODU0MzUxOCBDMTguMzAwMTkxNCw2LjQ5MzA2NDMzIDIxLjMxMDI2NTMsOC41NDM0MjMxOSAyMi42OTQ0NDEzLDExLjQ4ODA2NDIgTDI1LjgzMTMzNzMsMTEuNDk0OTYxNyBDMjQuMjk3MTI3MSw2LjkyMTQ0NjA1IDE5Ljk0MzYwMzcsMy42MDg2MjA0NSAxNC44MTY0ODY0LDMuNTk3MzAzNzUgQzguNDAyMjYxNTYsMy41ODMwMTU3OCAzLjE3MjM3ODIzLDguNzQwNDIyMzUgMy4xNTc4OTQ3NCwxNS4wOTM1MTQ1IEMzLjE0Mzc4NTIyLDIxLjQ0NjkyMDIgOC4zNTA1NjIwMiwyNi42Mjc0MjMyIDE0Ljc2NDU3NTksMjYuNjQxNTYxNCBDMTkuODkxNjkzMiwyNi42NTI5MjM0IDI0LjI1OTk4NzgsMjMuMzU5MzI3NCAyNS44MTQ4Nzc5LDE4Ljc5MjUwMDMgTDIyLjY3ODE5MjksMTguNzg1NjAyNyBaIiBpZD0iRmlsbC0zIiBmaWxsPSIjRkVGRUZFIj48L3BhdGg+CiAgICAgICAgICAgICAgICAgICAgPHBhdGggZD0iTTI2LjQyODk2MTEsMTUuMTQzMTAzOSBDMjYuNDI5OTg2NCwxNC43MTQ4MjY3IDI2LjQwMjk3NiwxNC4yOTMxMzM2IDI2LjM1NzYwNywxMy44NzY3NzA0IEwyMy40MTEzNjYyLDEzLjg3MDI5MDggQzIzLjQxMTU3NzMsMTMuODcxNTQ0OSAyMy40MTE1NzczLDEzLjg3MjY5NDUgMjMuNDExOTk5MywxMy44NzM4NDQxIEwxNC42NTk0NzgxLDEzLjg1NDYxNDUgTDE0LjY1Mzg4NjEsMTYuMzg3Mzg2MiBMMjYuMDAwNDU4MSwxNi40MTIzNjM4IEwyNi4wMDA0NTgxLDE2LjQwODgxMDUgTDI2LjM1MTgwNCwxNi40MDk0Mzc1IEMyNi4zOTkyODMyLDE1Ljk5MzI4MzMgMjYuNDI4MDg3MiwxNS41NzE1OTAyIDI2LjQyODk2MTEsMTUuMTQzMTAzOSIgaWQ9IkZpbGwtNSIgZmlsbD0iI0ZFRkVGRSI+PC9wYXRoPgogICAgICAgICAgICAgICAgPC9nPgogICAgICAgICAgICA8L2c+CiAgICAgICAgPC9nPgogICAgPC9nPgo8L3N2Zz4="><h1>企业情报系统</h1></a></div><ul class="ant-menu ant-menu-root ant-menu-vertical ant-menu-inline-collapsed ant-menu-light" role="menu" data-menu-list="true" style="padding-top: 49px;"><!----><li class="ant-menu-item" role="menuitem" tabindex="-1" data-menu-id="3" aria-disabled="false"><span role="img" aria-label="home" class="anticon anticon-home ant-menu-item-icon"><svg focusable="false" data-icon="home" width="1em" height="1em" fill="currentColor" aria-hidden="true" viewBox="64 64 896 896"><path d="M946.5 505L560.1 118.8l-25.9-25.9a31.5 31.5 0 00-44.4 0L77.5 505a63.9 63.9 0 00-18.8 46c.4 35.2 29.7 63.3 64.9 63.3h42.5V940h691.8V614.3h43.4c17.1 0 33.2-6.7 45.3-18.8a63.6 63.6 0 0018.7-45.3c0-17-6.7-33.1-18.8-45.2zM568 868H456V664h112v204zm217.9-325.7V868H632V640c0-22.1-17.9-40-40-40H432c-22.1 0-40 17.9-40 40v228H238.1V542.3h-96l370-369.7 23.1 23.1L882 542.3h-96.1z"></path></svg><!----></span><span class="ant-menu-title-content"><span>首页</span></span></li><!----><li class="ant-menu-item" role="menuitem" tabindex="-1" data-menu-id="4" aria-disabled="false"><span role="img" aria-label="file-search" class="anticon anticon-file-search ant-menu-item-icon"><svg focusable="false" data-icon="file-search" width="1em" height="1em" fill="currentColor" aria-hidden="true" viewBox="64 64 896 896"><path d="M688 312v-48c0-4.4-3.6-8-8-8H296c-4.4 0-8 3.6-8 8v48c0 4.4 3.6 8 8 8h384c4.4 0 8-3.6 8-8zm-392 88c-4.4 0-8 3.6-8 8v48c0 4.4 3.6 8 8 8h184c4.4 0 8-3.6 8-8v-48c0-4.4-3.6-8-8-8H296zm144 452H208V148h560v344c0 4.4 3.6 8 8 8h56c4.4 0 8-3.6 8-8V108c0-17.7-14.3-32-32-32H168c-17.7 0-32 14.3-32 32v784c0 17.7 14.3 32 32 32h272c4.4 0 8-3.6 8-8v-56c0-4.4-3.6-8-8-8zm445.7 51.5l-93.3-93.3C814.7 780.7 828 743.9 828 704c0-97.2-78.8-176-176-176s-176 78.8-176 176 78.8 176 176 176c35.8 0 69-10.7 96.8-29l94.7 94.7c1.6 1.6 3.6 2.3 5.6 2.3s4.1-.8 5.6-2.3l31-31a7.9 7.9 0 000-11.2zM652 816c-61.9 0-112-50.1-112-112s50.1-112 112-112 112 50.1 112 112-50.1 112-112 112z"></path></svg><!----></span><span class="ant-menu-title-content"><span>搜索</span></span></li><!----><li class="ant-menu-item ant-menu-item-selected" role="menuitem" tabindex="-1" data-menu-id="1" aria-disabled="false"><span role="img" aria-label="team" class="anticon anticon-team ant-menu-item-icon"><svg focusable="false" data-icon="team" width="1em" height="1em" fill="currentColor" aria-hidden="true" viewBox="64 64 896 896"><path d="M824.2 699.9a301.55 301.55 0 00-86.4-60.4C783.1 602.8 812 546.8 812 484c0-110.8-92.4-201.7-203.2-200-109.1 1.7-197 90.6-197 200 0 62.8 29 118.8 74.2 155.5a300.95 300.95 0 00-86.4 60.4C345 754.6 314 826.8 312 903.8a8 8 0 008 8.2h56c4.3 0 7.9-3.4 8-7.7 1.9-58 25.4-112.3 66.7-153.5A226.62 226.62 0 01612 684c60.9 0 118.2 23.7 161.3 66.8C814.5 792 838 846.3 840 904.3c.1 4.3 3.7 7.7 8 7.7h56a8 8 0 008-8.2c-2-77-33-149.2-87.8-203.9zM612 612c-34.2 0-66.4-13.3-90.5-37.5a126.86 126.86 0 01-37.5-91.8c.3-32.8 13.4-64.5 36.3-88 24-24.6 56.1-38.3 90.4-38.7 33.9-.3 66.8 12.9 91 36.6 24.8 24.3 38.4 56.8 38.4 91.4 0 34.2-13.3 66.3-37.5 90.5A127.3 127.3 0 01612 612zM361.5 510.4c-.9-8.7-1.4-17.5-1.4-26.4 0-15.9 1.5-31.4 4.3-46.5.7-3.6-1.2-7.3-4.5-8.8-13.6-6.1-26.1-14.5-36.9-25.1a127.54 127.54 0 01-38.7-95.4c.9-32.1 13.8-62.6 36.3-85.6 24.7-25.3 57.9-39.1 93.2-38.7 31.9.3 62.7 12.6 86 34.4 7.9 7.4 14.7 15.6 20.4 24.4 2 3.1 5.9 4.4 9.3 3.2 17.6-6.1 36.2-10.4 55.3-12.4 5.6-.6 8.8-6.6 6.3-11.6-32.5-64.3-98.9-108.7-175.7-109.9-110.9-1.7-203.3 89.2-203.3 199.9 0 62.8 28.9 118.8 74.2 155.5-31.8 14.7-61.1 35-86.5 60.4-54.8 54.7-85.8 126.9-87.8 204a8 8 0 008 8.2h56.1c4.3 0 7.9-3.4 8-7.7 1.9-58 25.4-112.3 66.7-153.5 29.4-29.4 65.4-49.8 104.7-59.7 3.9-1 6.5-4.7 6-8.7z"></path></svg><!----></span><span class="ant-menu-title-content"><span>全部客户</span></span></li><li class="ant-menu-submenu ant-menu-submenu-vertical" role="none" data-submenu-id="2"><!----><div class="ant-menu-submenu-title" tabindex="-1" data-menu-id="2" aria-expanded="false" aria-haspopup="true" aria-controls="sub_menu_1_$$_2-popup" aria-disabled="false"><span role="img" aria-label="file-protect" class="anticon anticon-file-protect ant-menu-item-icon"><svg focusable="false" data-icon="file-protect" width="1em" height="1em" fill="currentColor" aria-hidden="true" viewBox="64 64 896 896"><path d="M644.7 669.2a7.92 7.92 0 00-6.5-3.3H594c-6.5 0-10.3 7.4-6.5 12.7l73.8 102.1c3.2 4.4 9.7 4.4 12.9 0l114.2-158c3.8-5.3 0-12.7-6.5-12.7h-44.3c-2.6 0-5 1.2-6.5 3.3l-63.5 87.8-22.9-31.9zM688 306v-48c0-4.4-3.6-8-8-8H296c-4.4 0-8 3.6-8 8v48c0 4.4 3.6 8 8 8h384c4.4 0 8-3.6 8-8zm-392 88c-4.4 0-8 3.6-8 8v48c0 4.4 3.6 8 8 8h184c4.4 0 8-3.6 8-8v-48c0-4.4-3.6-8-8-8H296zm184 458H208V148h560v296c0 4.4 3.6 8 8 8h56c4.4 0 8-3.6 8-8V108c0-17.7-14.3-32-32-32H168c-17.7 0-32 14.3-32 32v784c0 17.7 14.3 32 32 32h312c4.4 0 8-3.6 8-8v-56c0-4.4-3.6-8-8-8zm402.6-320.8l-192-66.7c-.9-.3-1.7-.4-2.6-.4s-1.8.1-2.6.4l-192 66.7a7.96 7.96 0 00-5.4 7.5v251.1c0 2.5 1.1 4.8 3.1 6.3l192 150.2c1.4 1.1 3.2 1.7 4.9 1.7s3.5-.6 4.9-1.7l192-150.2c1.9-1.5 3.1-3.8 3.1-6.3V538.7c0-3.4-2.2-6.4-5.4-7.5zM826 763.7L688 871.6 550 763.7V577l138-48 138 48v186.7z"></path></svg><!----></span><span class="ant-menu-title-content"><span>监控报表</span></span><i class="ant-menu-submenu-arrow"></i></div><!----></li><!----><!----></ul><div class="ant-pro-sider-menu-triggleBox" style="width: 80px;"><div class="ant-pro-global-header-trigger"><span role="img" aria-label="menu-unfold" class="anticon anticon-menu-unfold"><svg focusable="false" data-icon="menu-unfold" width="1em" height="1em" fill="currentColor" aria-hidden="true" viewBox="64 64 896 896"><path d="M408 442h480c4.4 0 8-3.6 8-8v-56c0-4.4-3.6-8-8-8H408c-4.4 0-8 3.6-8 8v56c0 4.4 3.6 8 8 8zm-8 204c0 4.4 3.6 8 8 8h480c4.4 0 8-3.6 8-8v-56c0-4.4-3.6-8-8-8H408c-4.4 0-8 3.6-8 8v56zm504-486H120c-4.4 0-8 3.6-8 8v56c0 4.4 3.6 8 8 8h784c4.4 0 8-3.6 8-8v-56c0-4.4-3.6-8-8-8zm0 632H120c-4.4 0-8 3.6-8 8v56c0 4.4 3.6 8 8 8h784c4.4 0 8-3.6 8-8v-56c0-4.4-3.6-8-8-8zM142.4 642.1L298.7 519a8.84 8.84 0 000-13.9L142.4 381.9c-5.8-4.6-14.4-.5-14.4 6.9v246.3a8.9 8.9 0 0014.4 7z"></path></svg><!----></span></div></div></div><!----></aside><section class="ant-layout" style="padding-left: 80px; padding-top: 48px; transition: 0.2s;"><header class="ant-layout-header pro-layout-header" style="height: 48px; line-height: 48px; width: calc(100% - 80px);"><div class="ant-pro-global-header"><div class="e-layout-content-page-header"><div class="ant-breadcrumb"><span><span class="ant-breadcrumb-link"><a disabled="false">全部客户</a></span><span class="ant-breadcrumb-separator">/</span></span></div></div><div class="ant-pro-global-header-right"><div class="header-right"><div class="icon-box"><span role="img" aria-label="user" class="anticon anticon-user"><svg focusable="false" data-icon="user" width="1em" height="1em" fill="currentColor" aria-hidden="true" viewBox="64 64 896 896"><path d="M858.5 763.6a374 374 0 00-80.6-119.5 375.63 375.63 0 00-119.5-80.6c-.4-.2-.8-.3-1.2-.5C719.5 518 760 444.7 760 362c0-137-111-248-248-248S264 225 264 362c0 82.7 40.5 156 102.8 201.1-.4.2-.8.3-1.2.5-44.8 18.9-85 46-119.5 80.6a375.63 375.63 0 00-80.6 119.5A371.7 371.7 0 00136 901.8a8 8 0 008 8.2h60c4.4 0 7.9-3.5 8-7.8 2-77.2 33-149.5 87.8-204.3 56.7-56.7 132-87.9 212.2-87.9s155.5 31.2 212.2 87.9C779 752.7 810 825 812 902.2c.1 4.4 3.6 7.8 8 7.8h60a8 8 0 008-8.2c-1-47.8-10.9-94.3-29.5-138.2zM512 534c-45.9 0-89.1-17.9-121.6-50.4S340 407.9 340 362c0-45.9 17.9-89.1 50.4-121.6S466.1 190 512 190s89.1 17.9 121.6 50.4S684 316.1 684 362c0 45.9-17.9 89.1-50.4 121.6S557.9 534 512 534z"></path></svg><!----></span></div>wuyue</div></div></div></header><main class="ant-layout-content"><div class="pro-layout-content"><div class="content-box"><div class="ant-spin-nested-loading"><!----><div class="ant-spin-container"><div><div class="ant-spin-nested-loading"><!----><div class="ant-spin-container"><div class="ant-pro-render"><div class="ant-pro-search" layout="horizontal" style="margin-bottom: 16px;"><div class="ant-pro-grid-content no-padding-bottom" style="margin: 0px; padding: 24px;"><div class="ant-pro-form "><form autocomplete="off" class="ant-form ant-form-horizontal" style="width: auto;"><div class="ant-row" style="margin-left: -12px; margin-right: -12px; row-gap: 0px;"><div class="ant-col ant-col-6" style="padding-left: 12px; padding-right: 12px; display: block;"><div class="ant-row ant-form-item" style="row-gap: 0px;"><div class="ant-col ant-form-item-label ant-form-item-label-left ant-form-item-label-wrap" style="width: 100px;"><label for="basic_entName" class="ant-form-item-no-colon" title="">公司名称<!----></label></div><div class="ant-col ant-col-24 ant-form-item-control"><div class="ant-form-item-control-input"><div class="ant-form-item-control-input-content"><span class="ant-input-affix-wrapper" style="width: 100%;"><!----><input placeholder="请输入公司名称" type="text" id="basic_entName" isformitem="true" storeid="$store_1" config="[object Object]" class="ant-input" value=""><span class="ant-input-suffix"><span role="button" aria-label="close-circle" tabindex="-1" class="anticon anticon-close-circle ant-input-clear-icon-hidden ant-input-clear-icon-has-suffix ant-input-clear-icon"><svg focusable="false" class="" data-icon="close-circle" width="1em" height="1em" fill="currentColor" aria-hidden="true" fill-rule="evenodd" viewBox="64 64 896 896"><path d="M512 64c247.4 0 448 200.6 448 448S759.4 960 512 960 64 759.4 64 512 264.6 64 512 64zm127.98 274.82h-.04l-.08.06L512 466.75 384.14 338.88c-.04-.05-.06-.06-.08-.06a.12.12 0 00-.07 0c-.03 0-.05.01-.09.05l-45.02 45.02a.2.2 0 00-.05.09.12.12 0 000 .07v.02a.27.27 0 00.06.06L466.75 512 338.88 639.86c-.05.04-.06.06-.06.08a.12.12 0 000 .07c0 .03.01.05.05.09l45.02 45.02a.2.2 0 00.09.05.12.12 0 00.07 0c.02 0 .04-.01.08-.05L512 557.25l127.86 127.87c.04.04.06.05.08.05a.12.12 0 00.07 0c.03 0 .05-.01.09-.05l45.02-45.02a.2.2 0 00.05-.09.12.12 0 000-.07v-.02a.27.27 0 00-.05-.06L557.25 512l127.87-127.86c.04-.04.05-.06.05-.08a.12.12 0 000-.07c0-.03-.01-.05-.05-.09l-45.02-45.02a.2.2 0 00-.09-.05.12.12 0 00-.07 0z"></path></svg></span><!----></span></span></div><!----></div><!----><!----></div></div></div><div class="ant-col ant-col-6" style="padding-left: 12px; padding-right: 12px; display: block;"><div class="ant-row ant-form-item" style="row-gap: 0px;"><div class="ant-col ant-form-item-label ant-form-item-label-left ant-form-item-label-wrap" style="width: 100px;"><label for="basic_entStatus" class="ant-form-item-no-colon" title="">经营状态<!----></label></div><div class="ant-col ant-col-24 ant-form-item-control"><div class="ant-form-item-control-input"><div class="ant-form-item-control-input-content"><div class="ant-pro-select"><div class="ant-select ant-select-single ant-select-allow-clear ant-select-show-arrow" style="width: 100%;"><!----><!----><div class="ant-select-selector"><span class="ant-select-selection-search"><input type="search" id="basic_entStatus" autocomplete="off" class="ant-select-selection-search-input" role="combobox" aria-haspopup="listbox" aria-owns="basic_entStatus_list" aria-autocomplete="list" aria-controls="basic_entStatus_list" aria-activedescendant="basic_entStatus_list_0" readonly="" unselectable="on" value="" style="opacity: 0;"></span><span class="ant-select-selection-item" title="正常">正常</span><!----></div><span class="ant-select-arrow" unselectable="on" aria-hidden="true" style="user-select: none;"><span role="img" aria-label="down" class="anticon anticon-down ant-select-suffix"><svg focusable="false" class="" data-icon="down" width="1em" height="1em" fill="currentColor" aria-hidden="true" viewBox="64 64 896 896"><path d="M884 256h-75c-5.1 0-9.9 2.5-12.9 6.6L512 654.2 227.9 262.6c-3-4.1-7.8-6.6-12.9-6.6h-75c-6.5 0-10.3 7.4-6.5 12.7l352.6 486.1c12.8 17.6 39 17.6 51.7 0l352.6-486.1c3.9-5.3.1-12.7-6.4-12.7z"></path></svg></span></span><span class="ant-select-clear" unselectable="on" aria-hidden="true" style="user-select: none;"><span role="img" aria-label="close-circle" class="anticon anticon-close-circle"><svg focusable="false" class="" data-icon="close-circle" width="1em" height="1em" fill="currentColor" aria-hidden="true" fill-rule="evenodd" viewBox="64 64 896 896"><path d="M512 64c247.4 0 448 200.6 448 448S759.4 960 512 960 64 759.4 64 512 264.6 64 512 64zm127.98 274.82h-.04l-.08.06L512 466.75 384.14 338.88c-.04-.05-.06-.06-.08-.06a.12.12 0 00-.07 0c-.03 0-.05.01-.09.05l-45.02 45.02a.2.2 0 00-.05.09.12.12 0 000 .07v.02a.27.27 0 00.06.06L466.75 512 338.88 639.86c-.05.04-.06.06-.06.08a.12.12 0 000 .07c0 .03.01.05.05.09l45.02 45.02a.2.2 0 00.09.05.12.12 0 00.07 0c.02 0 .04-.01.08-.05L512 557.25l127.86 127.87c.04.04.06.05.08.05a.12.12 0 00.07 0c.03 0 .05-.01.09-.05l45.02-45.02a.2.2 0 00.05-.09.12.12 0 000-.07v-.02a.27.27 0 00-.05-.06L557.25 512l127.87-127.86c.04-.04.05-.06.05-.08a.12.12 0 000-.07c0-.03-.01-.05-.05-.09l-45.02-45.02a.2.2 0 00-.09-.05.12.12 0 00-.07 0z"></path></svg></span></span></div></div></div><!----></div><!----><!----></div></div></div><div class="ant-col ant-col-6" style="padding-left: 12px; padding-right: 12px; display: block;"><div class="ant-row ant-form-item" style="row-gap: 0px;"><div class="ant-col ant-form-item-label ant-form-item-label-left ant-form-item-label-wrap" style="width: 100px;"><label for="basic_judgeType" class="ant-form-item-no-colon" title="">是否名单客户<!----></label></div><div class="ant-col ant-col-24 ant-form-item-control"><div class="ant-form-item-control-input"><div class="ant-form-item-control-input-content"><div class="ant-pro-select"><div class="ant-select ant-select-single ant-select-allow-clear ant-select-show-arrow" style="width: 100%;"><!----><!----><div class="ant-select-selector"><span class="ant-select-selection-search"><input type="search" id="basic_judgeType" autocomplete="off" class="ant-select-selection-search-input" role="combobox" aria-haspopup="listbox" aria-owns="basic_judgeType_list" aria-autocomplete="list" aria-controls="basic_judgeType_list" aria-activedescendant="basic_judgeType_list_0" readonly="" unselectable="on" value="" style="opacity: 0;"></span><!----><span class="ant-select-selection-placeholder">请选择是否名单客户</span></div><span class="ant-select-arrow" unselectable="on" aria-hidden="true" style="user-select: none;"><span role="img" aria-label="down" class="anticon anticon-down ant-select-suffix"><svg focusable="false" class="" data-icon="down" width="1em" height="1em" fill="currentColor" aria-hidden="true" viewBox="64 64 896 896"><path d="M884 256h-75c-5.1 0-9.9 2.5-12.9 6.6L512 654.2 227.9 262.6c-3-4.1-7.8-6.6-12.9-6.6h-75c-6.5 0-10.3 7.4-6.5 12.7l352.6 486.1c12.8 17.6 39 17.6 51.7 0l352.6-486.1c3.9-5.3.1-12.7-6.4-12.7z"></path></svg></span></span><!----></div></div></div><!----></div><!----><!----></div></div></div><div class="ant-col ant-col-6" style="padding-left: 12px; padding-right: 12px; display: none;"><!----></div><div class="ant-col ant-col-6" style="padding-left: 12px; padding-right: 12px; display: none;"><div class="ant-row ant-form-item" style="row-gap: 0px;"><div class="ant-col ant-form-item-label ant-form-item-label-left ant-form-item-label-wrap" style="width: 100px;"><label for="basic_cityName" class="ant-form-item-no-colon" title="">所属地区<!----></label></div><div class="ant-col ant-col-24 ant-form-item-control"><div class="ant-form-item-control-input"><div class="ant-form-item-control-input-content"><div isformitem="true" storeid="$store_1" config="[object Object]" class="ant-select ant-cascader ant-select-multiple ant-select-allow-clear" style="width: 100%;"><!----><!----><div class="ant-select-selector"><div class="ant-select-selection-overflow"><!----><div class="ant-select-selection-overflow-item ant-select-selection-overflow-item-suffix" style="opacity: 1;"><div class="ant-select-selection-search" style="width: 0px;"><input type="search" id="basic_cityName" autocomplete="off" class="ant-select-selection-search-input" role="combobox" aria-haspopup="listbox" aria-owns="basic_cityName_list" aria-autocomplete="list" aria-controls="basic_cityName_list" readonly="" unselectable="on" value="" style="opacity: 0;"><span class="ant-select-selection-search-mirror" aria-hidden="true">&nbsp;</span></div></div><!----></div><span class="ant-select-selection-placeholder">请选择所属地区</span></div><!----><!----></div></div><!----></div><!----><!----></div></div></div><div class="ant-col ant-col-6" style="padding-left: 12px; padding-right: 12px; display: none;"><div class="ant-row ant-form-item" style="row-gap: 0px;"><div class="ant-col ant-form-item-label ant-form-item-label-left ant-form-item-label-wrap" style="width: 100px;"><label for="basic_staffSize" class="ant-form-item-no-colon" title="">企业规模<!----></label></div><div class="ant-col ant-col-24 ant-form-item-control"><div class="ant-form-item-control-input"><div class="ant-form-item-control-input-content"><div class="ant-pro-select"><div class="ant-select ant-select-multiple ant-select-allow-clear ant-select-show-search" style="width: 100%;"><!----><!----><div class="ant-select-selector"><div class="ant-select-selection-overflow"><!----><div class="ant-select-selection-overflow-item ant-select-selection-overflow-item-suffix" style="opacity: 1;"><div class="ant-select-selection-search" style="width: 0px;"><input type="search" id="basic_staffSize" autocomplete="off" class="ant-select-selection-search-input" role="combobox" aria-haspopup="listbox" aria-owns="basic_staffSize_list" aria-autocomplete="list" aria-controls="basic_staffSize_list" aria-activedescendant="basic_staffSize_list_0" readonly="" unselectable="on" value="" style="opacity: 0;"><span class="ant-select-selection-search-mirror" aria-hidden="true">&nbsp;</span></div></div><!----></div><span class="ant-select-selection-placeholder">请选择企业规模</span></div><!----><!----></div></div></div><!----></div><!----><!----></div></div></div><div class="ant-col ant-col-6" style="padding-left: 12px; padding-right: 12px; display: none;"><div class="ant-row ant-form-item" style="row-gap: 0px;"><div class="ant-col ant-form-item-label ant-form-item-label-left ant-form-item-label-wrap" style="width: 100px;"><label for="basic_financingStage" class="ant-form-item-no-colon" title="">融资轮次<!----></label></div><div class="ant-col ant-col-24 ant-form-item-control"><div class="ant-form-item-control-input"><div class="ant-form-item-control-input-content"><div class="ant-pro-select"><div class="ant-select ant-select-multiple ant-select-allow-clear ant-select-show-search" style="width: 100%;"><!----><!----><div class="ant-select-selector"><div class="ant-select-selection-overflow"><!----><div class="ant-select-selection-overflow-item ant-select-selection-overflow-item-suffix" style="opacity: 1;"><div class="ant-select-selection-search" style="width: 0px;"><input type="search" id="basic_financingStage" autocomplete="off" class="ant-select-selection-search-input" role="combobox" aria-haspopup="listbox" aria-owns="basic_financingStage_list" aria-autocomplete="list" aria-controls="basic_financingStage_list" aria-activedescendant="basic_financingStage_list_0" readonly="" unselectable="on" value="" style="opacity: 0;"><span class="ant-select-selection-search-mirror" aria-hidden="true">&nbsp;</span></div></div><!----></div><span class="ant-select-selection-placeholder">请选择融资轮次</span></div><!----><!----></div></div></div><!----></div><!----><!----></div></div></div><div class="ant-col ant-col-6" style="padding-left: 12px; padding-right: 12px; display: none;"><div class="ant-row ant-form-item" style="row-gap: 0px;"><div class="ant-col ant-form-item-label ant-form-item-label-left ant-form-item-label-wrap" style="width: 100px;"><label for="basic_clueType" class="ant-form-item-no-colon" title="">情报类型<!----></label></div><div class="ant-col ant-col-24 ant-form-item-control"><div class="ant-form-item-control-input"><div class="ant-form-item-control-input-content"><div class="ant-pro-select"><div class="ant-select ant-select-multiple ant-select-allow-clear ant-select-show-search" style="width: 100%;"><!----><!----><div class="ant-select-selector"><div class="ant-select-selection-overflow"><!----><div class="ant-select-selection-overflow-item ant-select-selection-overflow-item-suffix" style="opacity: 1;"><div class="ant-select-selection-search" style="width: 0px;"><input type="search" id="basic_clueType" autocomplete="off" class="ant-select-selection-search-input" role="combobox" aria-haspopup="listbox" aria-owns="basic_clueType_list" aria-autocomplete="list" aria-controls="basic_clueType_list" aria-activedescendant="basic_clueType_list_0" readonly="" unselectable="on" value="" style="opacity: 0;"><span class="ant-select-selection-search-mirror" aria-hidden="true">&nbsp;</span></div></div><!----></div><span class="ant-select-selection-placeholder">请选择情报类型</span></div><!----><!----></div></div></div><!----></div><!----><!----></div></div></div><div class="ant-col ant-col-6" style="padding-left: 12px; padding-right: 12px; display: none;"><div class="ant-row ant-form-item" style="row-gap: 0px;"><div class="ant-col ant-form-item-label ant-form-item-label-left ant-form-item-label-wrap" style="width: 100px;"><label for="basic_entType" class="ant-form-item-no-colon" title="">企业类型<!----></label></div><div class="ant-col ant-col-24 ant-form-item-control"><div class="ant-form-item-control-input"><div class="ant-form-item-control-input-content"><div class="ant-pro-select"><div class="ant-select ant-select-multiple ant-select-allow-clear ant-select-show-search" style="width: 100%;"><!----><!----><div class="ant-select-selector"><div class="ant-select-selection-overflow"><!----><div class="ant-select-selection-overflow-item ant-select-selection-overflow-item-suffix" style="opacity: 1;"><div class="ant-select-selection-search" style="width: 0px;"><input type="search" id="basic_entType" autocomplete="off" class="ant-select-selection-search-input" role="combobox" aria-haspopup="listbox" aria-owns="basic_entType_list" aria-autocomplete="list" aria-controls="basic_entType_list" aria-activedescendant="basic_entType_list_0" readonly="" unselectable="on" value="" style="opacity: 0;"><span class="ant-select-selection-search-mirror" aria-hidden="true">&nbsp;</span></div></div><!----></div><span class="ant-select-selection-placeholder">请选择企业类型</span></div><!----><!----></div></div></div><!----></div><!----><!----></div></div></div><div class="ant-col ant-col-6" style="padding-left: 12px; padding-right: 12px; display: none;"><div class="ant-row ant-form-item" style="row-gap: 0px;"><div class="ant-col ant-form-item-label ant-form-item-label-left ant-form-item-label-wrap" style="width: 100px;"><label for="basic_entIndustry" class="ant-form-item-no-colon" title="">所属行业<!----></label></div><div class="ant-col ant-col-24 ant-form-item-control"><div class="ant-form-item-control-input"><div class="ant-form-item-control-input-content"><div class="ant-pro-select"><div class="ant-select ant-select-multiple ant-select-allow-clear ant-select-show-search" style="width: 100%;"><!----><!----><div class="ant-select-selector"><div class="ant-select-selection-overflow"><!----><div class="ant-select-selection-overflow-item ant-select-selection-overflow-item-suffix" style="opacity: 1;"><div class="ant-select-selection-search" style="width: 0px;"><input type="search" id="basic_entIndustry" autocomplete="off" class="ant-select-selection-search-input" role="combobox" aria-haspopup="listbox" aria-owns="basic_entIndustry_list" aria-autocomplete="list" aria-controls="basic_entIndustry_list" aria-activedescendant="basic_entIndustry_list_0" readonly="" unselectable="on" value="" style="opacity: 0;"><span class="ant-select-selection-search-mirror" aria-hidden="true">&nbsp;</span></div></div><!----></div><span class="ant-select-selection-placeholder">请选择所属行业</span></div><!----><!----></div></div></div><!----></div><!----><!----></div></div></div><div class="ant-col ant-col-6" style="padding-left: 12px; padding-right: 12px; display: none;"><div class="ant-row ant-form-item" style="row-gap: 0px;"><div class="ant-col ant-form-item-label ant-form-item-label-left ant-form-item-label-wrap" style="width: 100px;"><label for="basic_time" class="ant-form-item-no-colon" title="">注册时间<!----></label></div><div class="ant-col ant-col-24 ant-form-item-control"><div class="ant-form-item-control-input"><div class="ant-form-item-control-input-content"><div class="ant-picker ant-picker-range" style="width: 100%;"><div class="ant-picker-input ant-picker-input-active"><input id="basic_time" readonly="" placeholder="开始时间" size="12" autocomplete="off" value=""></div><div class="ant-picker-range-separator"><span aria-label="to" class="ant-picker-separator"><span role="img" aria-label="swap-right" class="anticon anticon-swap-right"><svg focusable="false" class="" data-icon="swap-right" width="1em" height="1em" fill="currentColor" aria-hidden="true" viewBox="0 0 1024 1024"><path d="M873.1 596.2l-164-208A32 32 0 00684 376h-64.8c-6.7 0-10.4 7.7-6.3 13l144.3 183H152c-4.4 0-8 3.6-8 8v60c0 4.4 3.6 8 8 8h695.9c26.8 0 41.7-30.8 25.2-51.8z"></path></svg></span></span></div><div class="ant-picker-input"><input readonly="" placeholder="结束时间" size="12" autocomplete="off" value=""></div><div class="ant-picker-active-bar" style="left: 0px; width: 0px; position: absolute;"></div><span class="ant-picker-suffix"><span role="img" aria-label="calendar" class="anticon anticon-calendar"><svg focusable="false" class="" data-icon="calendar" width="1em" height="1em" fill="currentColor" aria-hidden="true" viewBox="64 64 896 896"><path d="M880 184H712v-64c0-4.4-3.6-8-8-8h-56c-4.4 0-8 3.6-8 8v64H384v-64c0-4.4-3.6-8-8-8h-56c-4.4 0-8 3.6-8 8v64H144c-17.7 0-32 14.3-32 32v664c0 17.7 14.3 32 32 32h736c17.7 0 32-14.3 32-32V216c0-17.7-14.3-32-32-32zm-40 656H184V460h656v380zM184 392V256h128v48c0 4.4 3.6 8 8 8h56c4.4 0 8-3.6 8-8v-48h256v48c0 4.4 3.6 8 8 8h56c4.4 0 8-3.6 8-8v-48h128v136H184z"></path></svg></span></span><!----><!----></div></div><!----></div><!----><!----></div></div></div><div class="ant-pro-search-buts" style="margin-bottom: 0px;"><button class="ant-btn ant-pro-search-but" type="button"><!----><span>重 置</span></button><button class="ant-btn ant-btn-primary ant-pro-search-but" type="button" ant-click-animating-without-extra-node="false" style="margin: 0px 8px;"><!----><span>查 询</span></button><a class="ant-pro-search-expand">展开<span role="img" aria-label="down" class="anticon anticon-down"><svg focusable="false" class="" data-icon="down" width="1em" height="1em" fill="currentColor" aria-hidden="true" viewBox="64 64 896 896"><path d="M884 256h-75c-5.1 0-9.9 2.5-12.9 6.6L512 654.2 227.9 262.6c-3-4.1-7.8-6.6-12.9-6.6h-75c-6.5 0-10.3 7.4-6.5 12.7l352.6 486.1c12.8 17.6 39 17.6 51.7 0l352.6-486.1c3.9-5.3.1-12.7-6.4-12.7z"></path></svg></span></a></div></div></form></div></div></div><div class="ant-pro-table" rowselection="true" rowkey="entId" pagination="[object Object]" style="overflow: initial; margin-bottom: 16px;"><div class="ant-pro-grid-content" style="padding: 24px; min-height: auto;"><div class="ant-pro-table-action"><div class="ant-pro-table-action-left"><div role="alert" class="ant-pro-table-alert ant-alert ant-alert-info" data-show="true" style="visibility: visible;"><span role="img" aria-label="info-circle" class="anticon anticon-info-circle ant-alert-icon"><svg focusable="false" class="" data-icon="info-circle" width="1em" height="1em" fill="currentColor" aria-hidden="true" viewBox="64 64 896 896"><path d="M512 64C264.6 64 64 264.6 64 512s200.6 448 448 448 448-200.6 448-448S759.4 64 512 64zm32 664c0 4.4-3.6 8-8 8h-48c-4.4 0-8-3.6-8-8V456c0-4.4 3.6-8 8-8h48c4.4 0 8 3.6 8 8v272zm-32-344a48.01 48.01 0 010-96 48.01 48.01 0 010 96z"></path></svg></span><div class="ant-alert-content"><div class="ant-alert-message"><div class="ant-pro-table-alert-message"><span style="margin-right: 12px;">已选择&nbsp;&nbsp;<a style="font-weight: 500;">0</a>&nbsp;&nbsp;项</span><span style="opacity: 0.65;"><div class="ant-space ant-space-horizontal ant-space-align-center" style="gap: 8px;"><div class="ant-space-item"><a config="[object Object]" storeid="$store_1" type="primary" style="margin-bottom: 16px; cursor: not-allowed;">下放抓取任务</a></div><!----></div></span></div></div><!----></div><!----></div><div class="ant-space ant-space-horizontal ant-space-align-center" style="gap: 8px;"><div class="ant-space-item"><button config="[object Object]" storeid="$store_1" class="ant-btn ant-btn-primary" type="button"><!----><span>批量导入</span></button></div><!----></div></div><div class="ant-pro-table-setting"><div class="ant-space ant-space-horizontal ant-space-align-center" style="gap: 16px;"><div class="ant-space-item" style=""><div class="ant-pro-table-setting-item"><div class="ant-divider ant-divider-vertical" role="separator" style="margin: 0px;"><!----></div></div></div><!----><div class="ant-space-item" style=""><div class="ant-pro-table-setting-item"><!----><!----><span role="img" aria-label="column-height" tabindex="-1" class="anticon anticon-column-height ant-pro-table-setting-icon ant-dropdown-trigger"><svg focusable="false" class="" data-icon="column-height" width="1em" height="1em" fill="currentColor" aria-hidden="true" viewBox="64 64 896 896"><path d="M840 836H184c-4.4 0-8 3.6-8 8v60c0 4.4 3.6 8 8 8h656c4.4 0 8-3.6 8-8v-60c0-4.4-3.6-8-8-8zm0-724H184c-4.4 0-8 3.6-8 8v60c0 4.4 3.6 8 8 8h656c4.4 0 8-3.6 8-8v-60c0-4.4-3.6-8-8-8zM610.8 378c6 0 9.4-7 5.7-11.7L515.7 238.7a7.14 7.14 0 00-11.3 0L403.6 366.3a7.23 7.23 0 005.7 11.7H476v268h-62.8c-6 0-9.4 7-5.7 11.7l100.8 127.5c2.9 3.7 8.5 3.7 11.3 0l100.8-127.5c3.7-4.7.4-11.7-5.7-11.7H548V378h62.8z"></path></svg></span></div></div><!----><div class="ant-space-item" style=""><div class="ant-pro-table-setting-item"><!----><span role="img" aria-label="fullscreen" tabindex="-1" class="anticon anticon-fullscreen ant-pro-table-setting-icon"><svg focusable="false" class="" data-icon="fullscreen" width="1em" height="1em" fill="currentColor" aria-hidden="true" viewBox="64 64 896 896"><path d="M290 236.4l43.9-43.9a8.01 8.01 0 00-4.7-13.6L169 160c-5.1-.6-9.5 3.7-8.9 8.9L179 329.1c.8 6.6 8.9 9.4 13.6 4.7l43.7-43.7L370 423.7c3.1 3.1 8.2 3.1 11.3 0l42.4-42.3c3.1-3.1 3.1-8.2 0-11.3L290 236.4zm352.7 187.3c3.1 3.1 8.2 3.1 11.3 0l133.7-133.6 43.7 43.7a8.01 8.01 0 0013.6-4.7L863.9 169c.6-5.1-3.7-9.5-8.9-8.9L694.8 179c-6.6.8-9.4 8.9-4.7 13.6l43.9 43.9L600.3 370a8.03 8.03 0 000 11.3l42.4 42.4zM845 694.9c-.8-6.6-8.9-9.4-13.6-4.7l-43.7 43.7L654 600.3a8.03 8.03 0 00-11.3 0l-42.4 42.3a8.03 8.03 0 000 11.3L734 787.6l-43.9 43.9a8.01 8.01 0 004.7 13.6L855 864c5.1.6 9.5-3.7 8.9-8.9L845 694.9zm-463.7-94.6a8.03 8.03 0 00-11.3 0L236.3 733.9l-43.7-43.7a8.01 8.01 0 00-13.6 4.7L160.1 855c-.6 5.1 3.7 9.5 8.9 8.9L329.2 845c6.6-.8 9.4-8.9 4.7-13.6L290 787.6 423.7 654c3.1-3.1 3.1-8.2 0-11.3l-42.4-42.4z"></path></svg></span></div></div><!----><div class="ant-space-item" style=""><div class="ant-pro-table-setting-item"><!----><span role="img" aria-label="reload" tabindex="-1" class="anticon anticon-reload ant-pro-table-setting-icon"><svg focusable="false" class="" data-icon="reload" width="1em" height="1em" fill="currentColor" aria-hidden="true" viewBox="64 64 896 896"><path d="M909.1 209.3l-56.4 44.1C775.8 155.1 656.2 92 521.9 92 290 92 102.3 279.5 102 511.5 101.7 743.7 289.8 932 521.9 932c181.3 0 335.8-115 394.6-276.1 1.5-4.2-.7-8.9-4.9-10.3l-56.7-19.5a8 8 0 00-10.1 4.8c-1.8 5-3.8 10-5.9 14.9-17.3 41-42.1 77.8-73.7 109.4A344.77 344.77 0 01655.9 829c-42.3 17.9-87.4 27-133.8 27-46.5 0-91.5-9.1-133.8-27A341.5 341.5 0 01279 755.2a342.16 342.16 0 01-73.7-109.4c-17.9-42.4-27-87.4-27-133.9s9.1-91.5 27-133.9c17.3-41 42.1-77.8 73.7-109.4 31.6-31.6 68.4-56.4 109.3-73.8 42.3-17.9 87.4-27 133.8-27 46.5 0 91.5 9.1 133.8 27a341.5 341.5 0 01109.3 73.8c9.9 9.9 19.2 20.4 27.8 31.4l-60.2 47a8 8 0 003 14.1l175.6 43c5 1.2 9.9-2.6 9.9-7.7l.8-180.9c-.1-6.6-7.8-10.3-13-6.2z"></path></svg></span></div></div><!----><div class="ant-space-item"><div class="ant-pro-table-setting-item"><!----><!----><span role="img" aria-label="setting" tabindex="-1" class="anticon anticon-setting ant-pro-table-setting-icon"><svg focusable="false" class="" data-icon="setting" width="1em" height="1em" fill="currentColor" aria-hidden="true" viewBox="64 64 896 896"><path d="M924.8 625.7l-65.5-56c3.1-19 4.7-38.4 4.7-57.8s-1.6-38.8-4.7-57.8l65.5-56a32.03 32.03 0 009.3-35.2l-.9-2.6a443.74 443.74 0 00-79.7-137.9l-1.8-2.1a32.12 32.12 0 00-35.1-9.5l-81.3 28.9c-30-24.6-63.5-44-99.7-57.6l-15.7-85a32.05 32.05 0 00-25.8-25.7l-2.7-.5c-52.1-9.4-106.9-9.4-159 0l-2.7.5a32.05 32.05 0 00-25.8 25.7l-15.8 85.4a351.86 351.86 0 00-99 57.4l-81.9-29.1a32 32 0 00-35.1 9.5l-1.8 2.1a446.02 446.02 0 00-79.7 137.9l-.9 2.6c-4.5 12.5-.8 26.5 9.3 35.2l66.3 56.6c-3.1 18.8-4.6 38-4.6 57.1 0 19.2 1.5 38.4 4.6 57.1L99 625.5a32.03 32.03 0 00-9.3 35.2l.9 2.6c18.1 50.4 44.9 96.9 79.7 137.9l1.8 2.1a32.12 32.12 0 0035.1 9.5l81.9-29.1c29.8 24.5 63.1 43.9 99 57.4l15.8 85.4a32.05 32.05 0 0025.8 25.7l2.7.5a449.4 449.4 0 00159 0l2.7-.5a32.05 32.05 0 0025.8-25.7l15.7-85a350 350 0 0099.7-57.6l81.3 28.9a32 32 0 0035.1-9.5l1.8-2.1c34.8-41.1 61.6-87.5 79.7-137.9l.9-2.6c4.5-12.3.8-26.3-9.3-35zM788.3 465.9c2.5 15.1 3.8 30.6 3.8 46.1s-1.3 31-3.8 46.1l-6.6 40.1 74.7 63.9a370.03 370.03 0 01-42.6 73.6L721 702.8l-31.4 25.8c-23.9 19.6-50.5 35-79.3 45.8l-38.1 14.3-17.9 97a377.5 377.5 0 01-85 0l-17.9-97.2-37.8-14.5c-28.5-10.8-55-26.2-78.7-45.7l-31.4-25.9-93.4 33.2c-17-22.9-31.2-47.6-42.6-73.6l75.5-64.5-6.5-40c-2.4-14.9-3.7-30.3-3.7-45.5 0-15.3 1.2-30.6 3.7-45.5l6.5-40-75.5-64.5c11.3-26.1 25.6-50.7 42.6-73.6l93.4 33.2 31.4-25.9c23.7-19.5 50.2-34.9 78.7-45.7l37.9-14.3 17.9-97.2c28.1-3.2 56.8-3.2 85 0l17.9 97 38.1 14.3c28.7 10.8 55.4 26.2 79.3 45.8l31.4 25.8 92.8-32.9c17 22.9 31.2 47.6 42.6 73.6L781.8 426l6.5 39.9zM512 326c-97.2 0-176 78.8-176 176s78.8 176 176 176 176-78.8 176-176-78.8-176-176-176zm79.2 255.2A111.6 111.6 0 01512 614c-29.9 0-58-11.7-79.2-32.8A111.6 111.6 0 01400 502c0-29.9 11.7-58 32.8-79.2C454 401.6 482.1 390 512 390c29.9 0 58 11.6 79.2 32.8A111.6 111.6 0 01624 502c0 29.9-11.7 58-32.8 79.2z"></path></svg></span></div></div><!----></div></div></div><div class="ant-table-wrapper"><div class="ant-spin-nested-loading"><!----><div class="ant-spin-container"><div class="ant-table ant-table-ping-right ant-table-fixed-header ant-table-fixed-column ant-table-scroll-horizontal ant-table-has-fix-left ant-table-small"><!----><div class="ant-table-container"><div class="ant-table-header" style="overflow: hidden;"><table style="table-layout: fixed;"><colgroup><col class="ant-table-selection-col" style="width: 60px;"><col style="width: 320px;"><col style="width: 130px;"><col style="width: 160px;"><col style="width: 150px;"><col style="width: 140px;"><col style="width: 140px;"><col style="width: 160px;"><col style="width: 140px;"><col style="width: 220px;"><col style="width: 220px;"><col style="width: 180px;"><col style="width: 120px;"><col style="width: 200px;"></colgroup><thead class="ant-table-thead"><tr><th class="ant-table-cell ant-table-cell-fix-left ant-table-selection-column" colstart="0" colend="0" style="position: sticky; left: 0px;"><!----><div class="ant-table-selection"><label class="ant-checkbox-wrapper"><span class="ant-checkbox"><input type="checkbox" class="ant-checkbox-input"><span class="ant-checkbox-inner"></span></span><!----></label><!----></div><!----></th><th class="ant-table-cell ant-table-cell-fix-left ant-table-cell-fix-left-last" colstart="1" colend="1" style="position: sticky; left: 60px;"><!---->公司名称<!----></th><th class="ant-table-cell" colstart="2" colend="2"><!---->是否名单客户<!----></th><th class="ant-table-cell" colstart="3" colend="3"><!---->判定渠道<!----></th><th class="ant-table-cell" colstart="4" colend="4"><!---->营业状态<!----></th><th class="ant-table-cell" colstart="5" colend="5"><!---->企业规模<!----></th><th class="ant-table-cell" colstart="6" colend="6"><!---->融资轮次<!----></th><th title="办公地址" class="ant-table-cell ant-table-cell-ellipsis" colstart="7" colend="7"><!---->办公地址<!----></th><th class="ant-table-cell" colstart="8" colend="8"><!---->注册城市<!----></th><th title="企业类型" class="ant-table-cell ant-table-cell-ellipsis" colstart="9" colend="9"><!---->企业类型<!----></th><th title="所属行业" class="ant-table-cell ant-table-cell-ellipsis" colstart="10" colend="10"><!---->所属行业<!----></th><th class="ant-table-cell" colstart="11" colend="11"><!---->推送CRM时间<!----></th><th class="ant-table-cell" colstart="12" colend="12"><!---->注册时间<!----></th><th class="ant-table-cell" colstart="13" colend="13"><!---->更新时间<!----></th></tr></thead><!----></table></div><div class="ant-table-body" style="overflow: auto scroll;"><table style="width: 100%; min-width: 100%; table-layout: fixed;"><colgroup><col class="ant-table-selection-col" style="width: 60px;"><col style="width: 320px;"><col style="width: 130px;"><col style="width: 160px;"><col style="width: 150px;"><col style="width: 140px;"><col style="width: 140px;"><col style="width: 160px;"><col style="width: 140px;"><col style="width: 220px;"><col style="width: 220px;"><col style="width: 180px;"><col style="width: 120px;"><col style="width: 200px;"></colgroup><tbody class="ant-table-tbody"><tr aria-hidden="true" class="ant-table-measure-row" style="height: 0px; font-size: 0px;"><td style="padding: 0px; border: 0px; height: 0px;"><div style="height: 0px; overflow: hidden;">&nbsp;</div></td><td style="padding: 0px; border: 0px; height: 0px;"><div style="height: 0px; overflow: hidden;">&nbsp;</div></td><td style="padding: 0px; border: 0px; height: 0px;"><div style="height: 0px; overflow: hidden;">&nbsp;</div></td><td style="padding: 0px; border: 0px; height: 0px;"><div style="height: 0px; overflow: hidden;">&nbsp;</div></td><td style="padding: 0px; border: 0px; height: 0px;"><div style="height: 0px; overflow: hidden;">&nbsp;</div></td><td style="padding: 0px; border: 0px; height: 0px;"><div style="height: 0px; overflow: hidden;">&nbsp;</div></td><td style="padding: 0px; border: 0px; height: 0px;"><div style="height: 0px; overflow: hidden;">&nbsp;</div></td><td style="padding: 0px; border: 0px; height: 0px;"><div style="height: 0px; overflow: hidden;">&nbsp;</div></td><td style="padding: 0px; border: 0px; height: 0px;"><div style="height: 0px; overflow: hidden;">&nbsp;</div></td><td style="padding: 0px; border: 0px; height: 0px;"><div style="height: 0px; overflow: hidden;">&nbsp;</div></td><td style="padding: 0px; border: 0px; height: 0px;"><div style="height: 0px; overflow: hidden;">&nbsp;</div></td><td style="padding: 0px; border: 0px; height: 0px;"><div style="height: 0px; overflow: hidden;">&nbsp;</div></td><td style="padding: 0px; border: 0px; height: 0px;"><div style="height: 0px; overflow: hidden;">&nbsp;</div></td><td style="padding: 0px; border: 0px; height: 0px;"><div style="height: 0px; overflow: hidden;">&nbsp;</div></td></tr><tr data-row-key="10432459" class="ant-table-row ant-table-row-level-0"><td class="ant-table-cell ant-table-cell-fix-left ant-table-selection-column" style="position: sticky; left: 0px;"><!----><label class="ant-checkbox-wrapper"><span class="ant-checkbox"><input type="checkbox" class="ant-checkbox-input"><span class="ant-checkbox-inner"></span></span><!----></label><!----></td><td class="ant-table-cell ant-table-cell-fix-left ant-table-cell-fix-left-last" style="position: sticky; left: 60px;"><!----><a storeid="$store_1" config="[object Object]" style="margin-right: 8px; display: none;" data-encry-flag="true">_--_5GVVeT3Z0_--_厦门市**********_--_</a><a storeid="$store_1" config="[object Object]" style="margin-right: 8px;" data-encry-show-flag="true"><span data-encryptor-id="5GVVeT3Z0" data-encryptor-flag="false" style="position:relative;display: inline-flex;align-items: center;white-space:nowrap;line-height: initial;width: 100%;">
                        <span class="encryptor-5GVVeT3Z0" style="white-space:wrap;overflow-wrap: break-word; max-width:calc(100% - 16px);">厦门市**********</span>
                        <i style="width: 16px;height: 16px;display: inline-block; cursor: pointer;" onclick="encryptorPhoneClick(event)">
                            <!--?xml version="1.0" standalone="no"?--><svg class="icon-encryptor" width="16px" height="16.00px" viewBox="0 0 1024 1024" version="1.1" xmlns="http://www.w3.org/2000/svg"><path fill="#e0620d" d="M221.041778 915.057778a79.104 79.104 0 0 1-78.848-78.848V520.817778a79.018667 79.018667 0 0 1 78.848-78.762667h50.830222v-96.711111a231.537778 231.537778 0 0 1 463.047111 0h-57.400889a174.165333 174.165333 0 1 0-348.302222 0v96.711111h475.904a78.563556 78.563556 0 0 1 78.819556 78.762667V836.266667a80.270222 80.270222 0 0 1-79.644445 78.848z m-21.560889-394.24V836.266667a21.589333 21.589333 0 0 0 21.560889 21.475555h584.106666a21.532444 21.532444 0 0 0 21.475556-21.475555V520.817778a21.532444 21.532444 0 0 0-21.475556-21.475556H221.041778a21.589333 21.589333 0 0 0-21.560889 21.475556z m272.355555 186.396444v-78.108444a37.774222 37.774222 0 0 1 38.058667-37.973334 37.290667 37.290667 0 0 1 37.973333 37.973334v78.848a38.599111 38.599111 0 0 1-37.973333 37.233778 37.831111 37.831111 0 0 1-38.030222-37.973334z"></path></svg>
                        </i>
                    </span></a><!----></td><td class="ant-table-cell"><!----><span storeid="$store_1" config="[object Object]" style="margin-right: 8px;">否</span><!----></td><td class="ant-table-cell"><!---->-<!----></td><td class="ant-table-cell"><!---->在营（开业）企业<!----></td><td class="ant-table-cell"><!---->-<!----></td><td class="ant-table-cell"><!----><!----></td><td title="" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis"></div><!----></td><td class="ant-table-cell"><!----><!----></td><td title="有限责任公司（自然人投资或控股）" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis">有限责任公司（自然人投资或控股）</div><!----></td><td title="租赁和商务服务业" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis">租赁和商务服务业</div><!----></td><td class="ant-table-cell"><!----><!----></td><td class="ant-table-cell"><!---->2023-09-26<!----></td><td class="ant-table-cell"><!---->2025-03-24 20:44:32<!----></td></tr><!----><tr data-row-key="10432455" class="ant-table-row ant-table-row-level-0"><td class="ant-table-cell ant-table-cell-fix-left ant-table-selection-column" style="position: sticky; left: 0px;"><!----><label class="ant-checkbox-wrapper"><span class="ant-checkbox"><input type="checkbox" class="ant-checkbox-input"><span class="ant-checkbox-inner"></span></span><!----></label><!----></td><td class="ant-table-cell ant-table-cell-fix-left ant-table-cell-fix-left-last" style="position: sticky; left: 60px;"><!----><a storeid="$store_1" config="[object Object]" style="margin-right: 8px; display: none;" data-encry-flag="true">_--_5rRwgOvig_--_企来企*************_--_</a><a storeid="$store_1" config="[object Object]" style="margin-right: 8px;" data-encry-show-flag="true"><span data-encryptor-id="5rRwgOvig" data-encryptor-flag="false" style="position:relative;display: inline-flex;align-items: center;white-space:nowrap;line-height: initial;width: 100%;">
                        <span class="encryptor-5rRwgOvig" style="white-space:wrap;overflow-wrap: break-word; max-width:calc(100% - 16px);">企来企*************</span>
                        <i style="width: 16px;height: 16px;display: inline-block; cursor: pointer;" onclick="encryptorPhoneClick(event)">
                            <!--?xml version="1.0" standalone="no"?--><svg class="icon-encryptor" width="16px" height="16.00px" viewBox="0 0 1024 1024" version="1.1" xmlns="http://www.w3.org/2000/svg"><path fill="#e0620d" d="M221.041778 915.057778a79.104 79.104 0 0 1-78.848-78.848V520.817778a79.018667 79.018667 0 0 1 78.848-78.762667h50.830222v-96.711111a231.537778 231.537778 0 0 1 463.047111 0h-57.400889a174.165333 174.165333 0 1 0-348.302222 0v96.711111h475.904a78.563556 78.563556 0 0 1 78.819556 78.762667V836.266667a80.270222 80.270222 0 0 1-79.644445 78.848z m-21.560889-394.24V836.266667a21.589333 21.589333 0 0 0 21.560889 21.475555h584.106666a21.532444 21.532444 0 0 0 21.475556-21.475555V520.817778a21.532444 21.532444 0 0 0-21.475556-21.475556H221.041778a21.589333 21.589333 0 0 0-21.560889 21.475556z m272.355555 186.396444v-78.108444a37.774222 37.774222 0 0 1 38.058667-37.973334 37.290667 37.290667 0 0 1 37.973333 37.973334v78.848a38.599111 38.599111 0 0 1-37.973333 37.233778 37.831111 37.831111 0 0 1-38.030222-37.973334z"></path></svg>
                        </i>
                    </span></a><!----></td><td class="ant-table-cell"><!----><span storeid="$store_1" config="[object Object]" style="margin-right: 8px;">否</span><!----></td><td class="ant-table-cell"><!---->-<!----></td><td class="ant-table-cell"><!---->在营（开业）企业<!----></td><td class="ant-table-cell"><!---->-<!----></td><td class="ant-table-cell"><!----><!----></td><td title="" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis"></div><!----></td><td class="ant-table-cell"><!----><!----></td><td title="有限责任公司（自然人投资或控股的法人独资）" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis">有限责任公司（自然人投资或控股的法人独资）</div><!----></td><td title="租赁和商务服务业" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis">租赁和商务服务业</div><!----></td><td class="ant-table-cell"><!----><!----></td><td class="ant-table-cell"><!---->2025-03-06<!----></td><td class="ant-table-cell"><!---->2025-03-10 19:47:59<!----></td></tr><!----><tr data-row-key="10432454" class="ant-table-row ant-table-row-level-0"><td class="ant-table-cell ant-table-cell-fix-left ant-table-selection-column" style="position: sticky; left: 0px;"><!----><label class="ant-checkbox-wrapper"><span class="ant-checkbox"><input type="checkbox" class="ant-checkbox-input"><span class="ant-checkbox-inner"></span></span><!----></label><!----></td><td class="ant-table-cell ant-table-cell-fix-left ant-table-cell-fix-left-last" style="position: sticky; left: 60px;"><!----><a storeid="$store_1" config="[object Object]" style="margin-right: 8px; display: none;" data-encry-flag="true">_--_5fjczRT3P_--_重庆复********_--_</a><a storeid="$store_1" config="[object Object]" style="margin-right: 8px;" data-encry-show-flag="true"><span data-encryptor-id="5fjczRT3P" data-encryptor-flag="false" style="position:relative;display: inline-flex;align-items: center;white-space:nowrap;line-height: initial;width: 100%;">
                        <span class="encryptor-5fjczRT3P" style="white-space:wrap;overflow-wrap: break-word; max-width:calc(100% - 16px);">重庆复********</span>
                        <i style="width: 16px;height: 16px;display: inline-block; cursor: pointer;" onclick="encryptorPhoneClick(event)">
                            <!--?xml version="1.0" standalone="no"?--><svg class="icon-encryptor" width="16px" height="16.00px" viewBox="0 0 1024 1024" version="1.1" xmlns="http://www.w3.org/2000/svg"><path fill="#e0620d" d="M221.041778 915.057778a79.104 79.104 0 0 1-78.848-78.848V520.817778a79.018667 79.018667 0 0 1 78.848-78.762667h50.830222v-96.711111a231.537778 231.537778 0 0 1 463.047111 0h-57.400889a174.165333 174.165333 0 1 0-348.302222 0v96.711111h475.904a78.563556 78.563556 0 0 1 78.819556 78.762667V836.266667a80.270222 80.270222 0 0 1-79.644445 78.848z m-21.560889-394.24V836.266667a21.589333 21.589333 0 0 0 21.560889 21.475555h584.106666a21.532444 21.532444 0 0 0 21.475556-21.475555V520.817778a21.532444 21.532444 0 0 0-21.475556-21.475556H221.041778a21.589333 21.589333 0 0 0-21.560889 21.475556z m272.355555 186.396444v-78.108444a37.774222 37.774222 0 0 1 38.058667-37.973334 37.290667 37.290667 0 0 1 37.973333 37.973334v78.848a38.599111 38.599111 0 0 1-37.973333 37.233778 37.831111 37.831111 0 0 1-38.030222-37.973334z"></path></svg>
                        </i>
                    </span></a><!----></td><td class="ant-table-cell"><!----><span storeid="$store_1" config="[object Object]" style="margin-right: 8px;">否</span><!----></td><td class="ant-table-cell"><!---->-<!----></td><td class="ant-table-cell"><!---->在营（开业）企业<!----></td><td class="ant-table-cell"><!---->-<!----></td><td class="ant-table-cell"><!----><!----></td><td title="" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis"></div><!----></td><td class="ant-table-cell"><!----><!----></td><td title="有限责任公司（自然人投资或控股）" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis">有限责任公司（自然人投资或控股）</div><!----></td><td title="批发和零售业" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis">批发和零售业</div><!----></td><td class="ant-table-cell"><!----><!----></td><td class="ant-table-cell"><!---->2022-10-26<!----></td><td class="ant-table-cell"><!---->2025-02-20 18:39:49<!----></td></tr><!----><tr data-row-key="10432452" class="ant-table-row ant-table-row-level-0"><td class="ant-table-cell ant-table-cell-fix-left ant-table-selection-column" style="position: sticky; left: 0px;"><!----><label class="ant-checkbox-wrapper"><span class="ant-checkbox"><input type="checkbox" class="ant-checkbox-input"><span class="ant-checkbox-inner"></span></span><!----></label><!----></td><td class="ant-table-cell ant-table-cell-fix-left ant-table-cell-fix-left-last" style="position: sticky; left: 60px;"><!----><a storeid="$store_1" config="[object Object]" style="margin-right: 8px; display: none;" data-encry-flag="true">_--_5RnUk5ca3_--_重庆合*********_--_</a><a storeid="$store_1" config="[object Object]" style="margin-right: 8px;" data-encry-show-flag="true"><span data-encryptor-id="5RnUk5ca3" data-encryptor-flag="false" style="position:relative;display: inline-flex;align-items: center;white-space:nowrap;line-height: initial;width: 100%;">
                        <span class="encryptor-5RnUk5ca3" style="white-space:wrap;overflow-wrap: break-word; max-width:calc(100% - 16px);">重庆合*********</span>
                        <i style="width: 16px;height: 16px;display: inline-block; cursor: pointer;" onclick="encryptorPhoneClick(event)">
                            <!--?xml version="1.0" standalone="no"?--><svg class="icon-encryptor" width="16px" height="16.00px" viewBox="0 0 1024 1024" version="1.1" xmlns="http://www.w3.org/2000/svg"><path fill="#e0620d" d="M221.041778 915.057778a79.104 79.104 0 0 1-78.848-78.848V520.817778a79.018667 79.018667 0 0 1 78.848-78.762667h50.830222v-96.711111a231.537778 231.537778 0 0 1 463.047111 0h-57.400889a174.165333 174.165333 0 1 0-348.302222 0v96.711111h475.904a78.563556 78.563556 0 0 1 78.819556 78.762667V836.266667a80.270222 80.270222 0 0 1-79.644445 78.848z m-21.560889-394.24V836.266667a21.589333 21.589333 0 0 0 21.560889 21.475555h584.106666a21.532444 21.532444 0 0 0 21.475556-21.475555V520.817778a21.532444 21.532444 0 0 0-21.475556-21.475556H221.041778a21.589333 21.589333 0 0 0-21.560889 21.475556z m272.355555 186.396444v-78.108444a37.774222 37.774222 0 0 1 38.058667-37.973334 37.290667 37.290667 0 0 1 37.973333 37.973334v78.848a38.599111 38.599111 0 0 1-37.973333 37.233778 37.831111 37.831111 0 0 1-38.030222-37.973334z"></path></svg>
                        </i>
                    </span></a><!----></td><td class="ant-table-cell"><!----><span storeid="$store_1" config="[object Object]" style="margin-right: 8px;">否</span><!----></td><td class="ant-table-cell"><!---->-<!----></td><td class="ant-table-cell"><!---->在营（开业）企业<!----></td><td class="ant-table-cell"><!---->-<!----></td><td class="ant-table-cell"><!----><!----></td><td title="" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis"></div><!----></td><td class="ant-table-cell"><!----><!----></td><td title="有限责任公司(自然人投资或控股)" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis">有限责任公司(自然人投资或控股)</div><!----></td><td title="批发和零售业" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis">批发和零售业</div><!----></td><td class="ant-table-cell"><!----><!----></td><td class="ant-table-cell"><!---->2024-11-12<!----></td><td class="ant-table-cell"><!---->2025-02-20 17:12:29<!----></td></tr><!----><tr data-row-key="10432449" class="ant-table-row ant-table-row-level-0"><td class="ant-table-cell ant-table-cell-fix-left ant-table-selection-column" style="position: sticky; left: 0px;"><!----><label class="ant-checkbox-wrapper"><span class="ant-checkbox"><input type="checkbox" class="ant-checkbox-input"><span class="ant-checkbox-inner"></span></span><!----></label><!----></td><td class="ant-table-cell ant-table-cell-fix-left ant-table-cell-fix-left-last" style="position: sticky; left: 60px;"><!----><a storeid="$store_1" config="[object Object]" style="margin-right: 8px; display: none;" data-encry-flag="true">_--_512CXHIpC_--_北京万********_--_</a><a storeid="$store_1" config="[object Object]" style="margin-right: 8px;" data-encry-show-flag="true"><span data-encryptor-id="512CXHIpC" data-encryptor-flag="false" style="position:relative;display: inline-flex;align-items: center;white-space:nowrap;line-height: initial;width: 100%;">
                        <span class="encryptor-512CXHIpC" style="white-space:wrap;overflow-wrap: break-word; max-width:calc(100% - 16px);">北京万********</span>
                        <i style="width: 16px;height: 16px;display: inline-block; cursor: pointer;" onclick="encryptorPhoneClick(event)">
                            <!--?xml version="1.0" standalone="no"?--><svg class="icon-encryptor" width="16px" height="16.00px" viewBox="0 0 1024 1024" version="1.1" xmlns="http://www.w3.org/2000/svg"><path fill="#e0620d" d="M221.041778 915.057778a79.104 79.104 0 0 1-78.848-78.848V520.817778a79.018667 79.018667 0 0 1 78.848-78.762667h50.830222v-96.711111a231.537778 231.537778 0 0 1 463.047111 0h-57.400889a174.165333 174.165333 0 1 0-348.302222 0v96.711111h475.904a78.563556 78.563556 0 0 1 78.819556 78.762667V836.266667a80.270222 80.270222 0 0 1-79.644445 78.848z m-21.560889-394.24V836.266667a21.589333 21.589333 0 0 0 21.560889 21.475555h584.106666a21.532444 21.532444 0 0 0 21.475556-21.475555V520.817778a21.532444 21.532444 0 0 0-21.475556-21.475556H221.041778a21.589333 21.589333 0 0 0-21.560889 21.475556z m272.355555 186.396444v-78.108444a37.774222 37.774222 0 0 1 38.058667-37.973334 37.290667 37.290667 0 0 1 37.973333 37.973334v78.848a38.599111 38.599111 0 0 1-37.973333 37.233778 37.831111 37.831111 0 0 1-38.030222-37.973334z"></path></svg>
                        </i>
                    </span></a><!----></td><td class="ant-table-cell"><!----><span storeid="$store_1" config="[object Object]" style="margin-right: 8px;">否</span><!----></td><td class="ant-table-cell"><!---->-<!----></td><td class="ant-table-cell"><!---->在营（开业）企业<!----></td><td class="ant-table-cell"><!---->2人<!----></td><td class="ant-table-cell"><!----><!----></td><td title="" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis"></div><!----></td><td class="ant-table-cell"><!----><!----></td><td title="有限责任公司(自然人独资)" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis">有限责任公司(自然人独资)</div><!----></td><td title="批发和零售业" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis">批发和零售业</div><!----></td><td class="ant-table-cell"><!----><!----></td><td class="ant-table-cell"><!---->2018-05-09<!----></td><td class="ant-table-cell"><!---->2025-02-13 15:03:12<!----></td></tr><!----><tr data-row-key="10432448" class="ant-table-row ant-table-row-level-0"><td class="ant-table-cell ant-table-cell-fix-left ant-table-selection-column" style="position: sticky; left: 0px;"><!----><label class="ant-checkbox-wrapper"><span class="ant-checkbox"><input type="checkbox" class="ant-checkbox-input"><span class="ant-checkbox-inner"></span></span><!----></label><!----></td><td class="ant-table-cell ant-table-cell-fix-left ant-table-cell-fix-left-last" style="position: sticky; left: 60px;"><!----><a storeid="$store_1" config="[object Object]" style="margin-right: 8px; display: none;" data-encry-flag="true">_--_5NbhF93cj_--_中广数*************_--_</a><a storeid="$store_1" config="[object Object]" style="margin-right: 8px;" data-encry-show-flag="true"><span data-encryptor-id="5NbhF93cj" data-encryptor-flag="false" style="position:relative;display: inline-flex;align-items: center;white-space:nowrap;line-height: initial;width: 100%;">
                        <span class="encryptor-5NbhF93cj" style="white-space:wrap;overflow-wrap: break-word; max-width:calc(100% - 16px);">中广数*************</span>
                        <i style="width: 16px;height: 16px;display: inline-block; cursor: pointer;" onclick="encryptorPhoneClick(event)">
                            <!--?xml version="1.0" standalone="no"?--><svg class="icon-encryptor" width="16px" height="16.00px" viewBox="0 0 1024 1024" version="1.1" xmlns="http://www.w3.org/2000/svg"><path fill="#e0620d" d="M221.041778 915.057778a79.104 79.104 0 0 1-78.848-78.848V520.817778a79.018667 79.018667 0 0 1 78.848-78.762667h50.830222v-96.711111a231.537778 231.537778 0 0 1 463.047111 0h-57.400889a174.165333 174.165333 0 1 0-348.302222 0v96.711111h475.904a78.563556 78.563556 0 0 1 78.819556 78.762667V836.266667a80.270222 80.270222 0 0 1-79.644445 78.848z m-21.560889-394.24V836.266667a21.589333 21.589333 0 0 0 21.560889 21.475555h584.106666a21.532444 21.532444 0 0 0 21.475556-21.475555V520.817778a21.532444 21.532444 0 0 0-21.475556-21.475556H221.041778a21.589333 21.589333 0 0 0-21.560889 21.475556z m272.355555 186.396444v-78.108444a37.774222 37.774222 0 0 1 38.058667-37.973334 37.290667 37.290667 0 0 1 37.973333 37.973334v78.848a38.599111 38.599111 0 0 1-37.973333 37.233778 37.831111 37.831111 0 0 1-38.030222-37.973334z"></path></svg>
                        </i>
                    </span></a><!----></td><td class="ant-table-cell"><!----><span storeid="$store_1" config="[object Object]" style="margin-right: 8px;">否</span><!----></td><td class="ant-table-cell"><!---->-<!----></td><td class="ant-table-cell"><!---->在营（开业）企业<!----></td><td class="ant-table-cell"><!---->-<!----></td><td class="ant-table-cell"><!----><!----></td><td title="" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis"></div><!----></td><td class="ant-table-cell"><!----><!----></td><td title="其他有限责任公司" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis">其他有限责任公司</div><!----></td><td title="文化、体育和娱乐业" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis">文化、体育和娱乐业</div><!----></td><td class="ant-table-cell"><!----><!----></td><td class="ant-table-cell"><!---->2018-10-31<!----></td><td class="ant-table-cell"><!---->2025-02-13 15:03:02<!----></td></tr><!----><tr data-row-key="10432447" class="ant-table-row ant-table-row-level-0"><td class="ant-table-cell ant-table-cell-fix-left ant-table-selection-column" style="position: sticky; left: 0px;"><!----><label class="ant-checkbox-wrapper"><span class="ant-checkbox"><input type="checkbox" class="ant-checkbox-input"><span class="ant-checkbox-inner"></span></span><!----></label><!----></td><td class="ant-table-cell ant-table-cell-fix-left ant-table-cell-fix-left-last" style="position: sticky; left: 60px;"><!----><a storeid="$store_1" config="[object Object]" style="margin-right: 8px; display: none;" data-encry-flag="true">_--_5oj79sy7F_--_北京铭***********_--_</a><a storeid="$store_1" config="[object Object]" style="margin-right: 8px;" data-encry-show-flag="true"><span data-encryptor-id="5oj79sy7F" data-encryptor-flag="false" style="position:relative;display: inline-flex;align-items: center;white-space:nowrap;line-height: initial;width: 100%;">
                        <span class="encryptor-5oj79sy7F" style="white-space:wrap;overflow-wrap: break-word; max-width:calc(100% - 16px);">北京铭***********</span>
                        <i style="width: 16px;height: 16px;display: inline-block; cursor: pointer;" onclick="encryptorPhoneClick(event)">
                            <!--?xml version="1.0" standalone="no"?--><svg class="icon-encryptor" width="16px" height="16.00px" viewBox="0 0 1024 1024" version="1.1" xmlns="http://www.w3.org/2000/svg"><path fill="#e0620d" d="M221.041778 915.057778a79.104 79.104 0 0 1-78.848-78.848V520.817778a79.018667 79.018667 0 0 1 78.848-78.762667h50.830222v-96.711111a231.537778 231.537778 0 0 1 463.047111 0h-57.400889a174.165333 174.165333 0 1 0-348.302222 0v96.711111h475.904a78.563556 78.563556 0 0 1 78.819556 78.762667V836.266667a80.270222 80.270222 0 0 1-79.644445 78.848z m-21.560889-394.24V836.266667a21.589333 21.589333 0 0 0 21.560889 21.475555h584.106666a21.532444 21.532444 0 0 0 21.475556-21.475555V520.817778a21.532444 21.532444 0 0 0-21.475556-21.475556H221.041778a21.589333 21.589333 0 0 0-21.560889 21.475556z m272.355555 186.396444v-78.108444a37.774222 37.774222 0 0 1 38.058667-37.973334 37.290667 37.290667 0 0 1 37.973333 37.973334v78.848a38.599111 38.599111 0 0 1-37.973333 37.233778 37.831111 37.831111 0 0 1-38.030222-37.973334z"></path></svg>
                        </i>
                    </span></a><!----></td><td class="ant-table-cell"><!----><span storeid="$store_1" config="[object Object]" style="margin-right: 8px;">否</span><!----></td><td class="ant-table-cell"><!---->-<!----></td><td class="ant-table-cell"><!---->在营（开业）企业<!----></td><td class="ant-table-cell"><!---->-<!----></td><td class="ant-table-cell"><!---->战略融资<!----></td><td title="" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis"></div><!----></td><td class="ant-table-cell"><!----><!----></td><td title="有限责任公司(自然人投资或控股)" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis">有限责任公司(自然人投资或控股)</div><!----></td><td title="租赁和商务服务业" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis">租赁和商务服务业</div><!----></td><td class="ant-table-cell"><!----><!----></td><td class="ant-table-cell"><!---->2014-10-10<!----></td><td class="ant-table-cell"><!---->2025-02-12 20:48:15<!----></td></tr><!----><tr data-row-key="10432446" class="ant-table-row ant-table-row-level-0"><td class="ant-table-cell ant-table-cell-fix-left ant-table-selection-column" style="position: sticky; left: 0px;"><!----><label class="ant-checkbox-wrapper"><span class="ant-checkbox"><input type="checkbox" class="ant-checkbox-input"><span class="ant-checkbox-inner"></span></span><!----></label><!----></td><td class="ant-table-cell ant-table-cell-fix-left ant-table-cell-fix-left-last" style="position: sticky; left: 60px;"><!----><a storeid="$store_1" config="[object Object]" style="margin-right: 8px; display: none;" data-encry-flag="true">_--_5BURMPKIb_--_金账本************_--_</a><a storeid="$store_1" config="[object Object]" style="margin-right: 8px;" data-encry-show-flag="true"><span data-encryptor-id="5BURMPKIb" data-encryptor-flag="false" style="position:relative;display: inline-flex;align-items: center;white-space:nowrap;line-height: initial;width: 100%;">
                        <span class="encryptor-5BURMPKIb" style="white-space:wrap;overflow-wrap: break-word; max-width:calc(100% - 16px);">金账本************</span>
                        <i style="width: 16px;height: 16px;display: inline-block; cursor: pointer;" onclick="encryptorPhoneClick(event)">
                            <!--?xml version="1.0" standalone="no"?--><svg class="icon-encryptor" width="16px" height="16.00px" viewBox="0 0 1024 1024" version="1.1" xmlns="http://www.w3.org/2000/svg"><path fill="#e0620d" d="M221.041778 915.057778a79.104 79.104 0 0 1-78.848-78.848V520.817778a79.018667 79.018667 0 0 1 78.848-78.762667h50.830222v-96.711111a231.537778 231.537778 0 0 1 463.047111 0h-57.400889a174.165333 174.165333 0 1 0-348.302222 0v96.711111h475.904a78.563556 78.563556 0 0 1 78.819556 78.762667V836.266667a80.270222 80.270222 0 0 1-79.644445 78.848z m-21.560889-394.24V836.266667a21.589333 21.589333 0 0 0 21.560889 21.475555h584.106666a21.532444 21.532444 0 0 0 21.475556-21.475555V520.817778a21.532444 21.532444 0 0 0-21.475556-21.475556H221.041778a21.589333 21.589333 0 0 0-21.560889 21.475556z m272.355555 186.396444v-78.108444a37.774222 37.774222 0 0 1 38.058667-37.973334 37.290667 37.290667 0 0 1 37.973333 37.973334v78.848a38.599111 38.599111 0 0 1-37.973333 37.233778 37.831111 37.831111 0 0 1-38.030222-37.973334z"></path></svg>
                        </i>
                    </span></a><!----></td><td class="ant-table-cell"><!----><span storeid="$store_1" config="[object Object]" style="margin-right: 8px;">否</span><!----></td><td class="ant-table-cell"><!---->-<!----></td><td class="ant-table-cell"><!---->在营（开业）企业<!----></td><td class="ant-table-cell"><!---->-<!----></td><td class="ant-table-cell"><!----><!----></td><td title="" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis"></div><!----></td><td class="ant-table-cell"><!----><!----></td><td title="有限责任公司(自然人投资或控股)" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis">有限责任公司(自然人投资或控股)</div><!----></td><td title="租赁和商务服务业" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis">租赁和商务服务业</div><!----></td><td class="ant-table-cell"><!----><!----></td><td class="ant-table-cell"><!---->2019-12-24<!----></td><td class="ant-table-cell"><!---->2025-02-12 17:25:24<!----></td></tr><!----><tr data-row-key="10432445" class="ant-table-row ant-table-row-level-0"><td class="ant-table-cell ant-table-cell-fix-left ant-table-selection-column" style="position: sticky; left: 0px;"><!----><label class="ant-checkbox-wrapper"><span class="ant-checkbox"><input type="checkbox" class="ant-checkbox-input"><span class="ant-checkbox-inner"></span></span><!----></label><!----></td><td class="ant-table-cell ant-table-cell-fix-left ant-table-cell-fix-left-last" style="position: sticky; left: 60px;"><!----><a storeid="$store_1" config="[object Object]" style="margin-right: 8px; display: none;" data-encry-flag="true">_--_5nQqmySlm_--_南昌昌*********_--_</a><a storeid="$store_1" config="[object Object]" style="margin-right: 8px;" data-encry-show-flag="true"><span data-encryptor-id="5nQqmySlm" data-encryptor-flag="false" style="position:relative;display: inline-flex;align-items: center;white-space:nowrap;line-height: initial;width: 100%;">
                        <span class="encryptor-5nQqmySlm" style="white-space:wrap;overflow-wrap: break-word; max-width:calc(100% - 16px);">南昌昌*********</span>
                        <i style="width: 16px;height: 16px;display: inline-block; cursor: pointer;" onclick="encryptorPhoneClick(event)">
                            <!--?xml version="1.0" standalone="no"?--><svg class="icon-encryptor" width="16px" height="16.00px" viewBox="0 0 1024 1024" version="1.1" xmlns="http://www.w3.org/2000/svg"><path fill="#e0620d" d="M221.041778 915.057778a79.104 79.104 0 0 1-78.848-78.848V520.817778a79.018667 79.018667 0 0 1 78.848-78.762667h50.830222v-96.711111a231.537778 231.537778 0 0 1 463.047111 0h-57.400889a174.165333 174.165333 0 1 0-348.302222 0v96.711111h475.904a78.563556 78.563556 0 0 1 78.819556 78.762667V836.266667a80.270222 80.270222 0 0 1-79.644445 78.848z m-21.560889-394.24V836.266667a21.589333 21.589333 0 0 0 21.560889 21.475555h584.106666a21.532444 21.532444 0 0 0 21.475556-21.475555V520.817778a21.532444 21.532444 0 0 0-21.475556-21.475556H221.041778a21.589333 21.589333 0 0 0-21.560889 21.475556z m272.355555 186.396444v-78.108444a37.774222 37.774222 0 0 1 38.058667-37.973334 37.290667 37.290667 0 0 1 37.973333 37.973334v78.848a38.599111 38.599111 0 0 1-37.973333 37.233778 37.831111 37.831111 0 0 1-38.030222-37.973334z"></path></svg>
                        </i>
                    </span></a><!----></td><td class="ant-table-cell"><!----><span storeid="$store_1" config="[object Object]" style="margin-right: 8px;">否</span><!----></td><td class="ant-table-cell"><!---->-<!----></td><td class="ant-table-cell"><!---->在营（开业）企业<!----></td><td class="ant-table-cell"><!---->0人<!----></td><td class="ant-table-cell"><!----><!----></td><td title="" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis"></div><!----></td><td class="ant-table-cell"><!----><!----></td><td title="有限责任公司自然人投资或控股" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis">有限责任公司自然人投资或控股</div><!----></td><td title="租赁和商务服务业" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis">租赁和商务服务业</div><!----></td><td class="ant-table-cell"><!----><!----></td><td class="ant-table-cell"><!---->2022-11-23<!----></td><td class="ant-table-cell"><!---->2025-02-12 16:15:18<!----></td></tr><!----><tr data-row-key="10432443" class="ant-table-row ant-table-row-level-0"><td class="ant-table-cell ant-table-cell-fix-left ant-table-selection-column" style="position: sticky; left: 0px;"><!----><label class="ant-checkbox-wrapper"><span class="ant-checkbox"><input type="checkbox" class="ant-checkbox-input"><span class="ant-checkbox-inner"></span></span><!----></label><!----></td><td class="ant-table-cell ant-table-cell-fix-left ant-table-cell-fix-left-last" style="position: sticky; left: 60px;"><!----><a storeid="$store_1" config="[object Object]" style="margin-right: 8px; display: none;" data-encry-flag="true">_--_5MYymKdAR_--_北京众***********_--_</a><a storeid="$store_1" config="[object Object]" style="margin-right: 8px;" data-encry-show-flag="true"><span data-encryptor-id="5MYymKdAR" data-encryptor-flag="false" style="position:relative;display: inline-flex;align-items: center;white-space:nowrap;line-height: initial;width: 100%;">
                        <span class="encryptor-5MYymKdAR" style="white-space:wrap;overflow-wrap: break-word; max-width:calc(100% - 16px);">北京众***********</span>
                        <i style="width: 16px;height: 16px;display: inline-block; cursor: pointer;" onclick="encryptorPhoneClick(event)">
                            <!--?xml version="1.0" standalone="no"?--><svg class="icon-encryptor" width="16px" height="16.00px" viewBox="0 0 1024 1024" version="1.1" xmlns="http://www.w3.org/2000/svg"><path fill="#e0620d" d="M221.041778 915.057778a79.104 79.104 0 0 1-78.848-78.848V520.817778a79.018667 79.018667 0 0 1 78.848-78.762667h50.830222v-96.711111a231.537778 231.537778 0 0 1 463.047111 0h-57.400889a174.165333 174.165333 0 1 0-348.302222 0v96.711111h475.904a78.563556 78.563556 0 0 1 78.819556 78.762667V836.266667a80.270222 80.270222 0 0 1-79.644445 78.848z m-21.560889-394.24V836.266667a21.589333 21.589333 0 0 0 21.560889 21.475555h584.106666a21.532444 21.532444 0 0 0 21.475556-21.475555V520.817778a21.532444 21.532444 0 0 0-21.475556-21.475556H221.041778a21.589333 21.589333 0 0 0-21.560889 21.475556z m272.355555 186.396444v-78.108444a37.774222 37.774222 0 0 1 38.058667-37.973334 37.290667 37.290667 0 0 1 37.973333 37.973334v78.848a38.599111 38.599111 0 0 1-37.973333 37.233778 37.831111 37.831111 0 0 1-38.030222-37.973334z"></path></svg>
                        </i>
                    </span></a><!----></td><td class="ant-table-cell"><!----><span storeid="$store_1" config="[object Object]" style="margin-right: 8px;">否</span><!----></td><td class="ant-table-cell"><!---->-<!----></td><td class="ant-table-cell"><!---->在营（开业）企业<!----></td><td class="ant-table-cell"><!---->-<!----></td><td class="ant-table-cell"><!----><!----></td><td title="" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis"></div><!----></td><td class="ant-table-cell"><!----><!----></td><td title="有限责任公司(自然人投资或控股)" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis">有限责任公司(自然人投资或控股)</div><!----></td><td title="科学研究和技术服务业" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis">科学研究和技术服务业</div><!----></td><td class="ant-table-cell"><!----><!----></td><td class="ant-table-cell"><!---->2024-06-18<!----></td><td class="ant-table-cell"><!---->2025-02-12 16:14:20<!----></td></tr><!----><tr data-row-key="10432442" class="ant-table-row ant-table-row-level-0"><td class="ant-table-cell ant-table-cell-fix-left ant-table-selection-column" style="position: sticky; left: 0px;"><!----><label class="ant-checkbox-wrapper"><span class="ant-checkbox"><input type="checkbox" class="ant-checkbox-input"><span class="ant-checkbox-inner"></span></span><!----></label><!----></td><td class="ant-table-cell ant-table-cell-fix-left ant-table-cell-fix-left-last" style="position: sticky; left: 60px;"><!----><a storeid="$store_1" config="[object Object]" style="margin-right: 8px; display: none;" data-encry-flag="true">_--_5LWDWTbC4_--_北京视*********_--_</a><a storeid="$store_1" config="[object Object]" style="margin-right: 8px;" data-encry-show-flag="true"><span data-encryptor-id="5LWDWTbC4" data-encryptor-flag="false" style="position:relative;display: inline-flex;align-items: center;white-space:nowrap;line-height: initial;width: 100%;">
                        <span class="encryptor-5LWDWTbC4" style="white-space:wrap;overflow-wrap: break-word; max-width:calc(100% - 16px);">北京视*********</span>
                        <i style="width: 16px;height: 16px;display: inline-block; cursor: pointer;" onclick="encryptorPhoneClick(event)">
                            <!--?xml version="1.0" standalone="no"?--><svg class="icon-encryptor" width="16px" height="16.00px" viewBox="0 0 1024 1024" version="1.1" xmlns="http://www.w3.org/2000/svg"><path fill="#e0620d" d="M221.041778 915.057778a79.104 79.104 0 0 1-78.848-78.848V520.817778a79.018667 79.018667 0 0 1 78.848-78.762667h50.830222v-96.711111a231.537778 231.537778 0 0 1 463.047111 0h-57.400889a174.165333 174.165333 0 1 0-348.302222 0v96.711111h475.904a78.563556 78.563556 0 0 1 78.819556 78.762667V836.266667a80.270222 80.270222 0 0 1-79.644445 78.848z m-21.560889-394.24V836.266667a21.589333 21.589333 0 0 0 21.560889 21.475555h584.106666a21.532444 21.532444 0 0 0 21.475556-21.475555V520.817778a21.532444 21.532444 0 0 0-21.475556-21.475556H221.041778a21.589333 21.589333 0 0 0-21.560889 21.475556z m272.355555 186.396444v-78.108444a37.774222 37.774222 0 0 1 38.058667-37.973334 37.290667 37.290667 0 0 1 37.973333 37.973334v78.848a38.599111 38.599111 0 0 1-37.973333 37.233778 37.831111 37.831111 0 0 1-38.030222-37.973334z"></path></svg>
                        </i>
                    </span></a><!----></td><td class="ant-table-cell"><!----><span storeid="$store_1" config="[object Object]" style="margin-right: 8px;">否</span><!----></td><td class="ant-table-cell"><!---->-<!----></td><td class="ant-table-cell"><!---->在营（开业）企业<!----></td><td class="ant-table-cell"><!---->-<!----></td><td class="ant-table-cell"><!----><!----></td><td title="" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis"></div><!----></td><td class="ant-table-cell"><!----><!----></td><td title="有限责任公司(自然人投资或控股)" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis">有限责任公司(自然人投资或控股)</div><!----></td><td title="科学研究和技术服务业" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis">科学研究和技术服务业</div><!----></td><td class="ant-table-cell"><!----><!----></td><td class="ant-table-cell"><!---->2020-05-18<!----></td><td class="ant-table-cell"><!---->2025-02-12 16:13:46<!----></td></tr><!----><tr data-row-key="10432441" class="ant-table-row ant-table-row-level-0"><td class="ant-table-cell ant-table-cell-fix-left ant-table-selection-column" style="position: sticky; left: 0px;"><!----><label class="ant-checkbox-wrapper"><span class="ant-checkbox"><input type="checkbox" class="ant-checkbox-input"><span class="ant-checkbox-inner"></span></span><!----></label><!----></td><td class="ant-table-cell ant-table-cell-fix-left ant-table-cell-fix-left-last" style="position: sticky; left: 60px;"><!----><a storeid="$store_1" config="[object Object]" style="margin-right: 8px; display: none;" data-encry-flag="true">_--_5WqnD9fv2_--_北京通***********_--_</a><a storeid="$store_1" config="[object Object]" style="margin-right: 8px;" data-encry-show-flag="true"><span data-encryptor-id="5WqnD9fv2" data-encryptor-flag="false" style="position:relative;display: inline-flex;align-items: center;white-space:nowrap;line-height: initial;width: 100%;">
                        <span class="encryptor-5WqnD9fv2" style="white-space:wrap;overflow-wrap: break-word; max-width:calc(100% - 16px);">北京通***********</span>
                        <i style="width: 16px;height: 16px;display: inline-block; cursor: pointer;" onclick="encryptorPhoneClick(event)">
                            <!--?xml version="1.0" standalone="no"?--><svg class="icon-encryptor" width="16px" height="16.00px" viewBox="0 0 1024 1024" version="1.1" xmlns="http://www.w3.org/2000/svg"><path fill="#e0620d" d="M221.041778 915.057778a79.104 79.104 0 0 1-78.848-78.848V520.817778a79.018667 79.018667 0 0 1 78.848-78.762667h50.830222v-96.711111a231.537778 231.537778 0 0 1 463.047111 0h-57.400889a174.165333 174.165333 0 1 0-348.302222 0v96.711111h475.904a78.563556 78.563556 0 0 1 78.819556 78.762667V836.266667a80.270222 80.270222 0 0 1-79.644445 78.848z m-21.560889-394.24V836.266667a21.589333 21.589333 0 0 0 21.560889 21.475555h584.106666a21.532444 21.532444 0 0 0 21.475556-21.475555V520.817778a21.532444 21.532444 0 0 0-21.475556-21.475556H221.041778a21.589333 21.589333 0 0 0-21.560889 21.475556z m272.355555 186.396444v-78.108444a37.774222 37.774222 0 0 1 38.058667-37.973334 37.290667 37.290667 0 0 1 37.973333 37.973334v78.848a38.599111 38.599111 0 0 1-37.973333 37.233778 37.831111 37.831111 0 0 1-38.030222-37.973334z"></path></svg>
                        </i>
                    </span></a><!----></td><td class="ant-table-cell"><!----><span storeid="$store_1" config="[object Object]" style="margin-right: 8px;">否</span><!----></td><td class="ant-table-cell"><!---->-<!----></td><td class="ant-table-cell"><!---->在营（开业）企业<!----></td><td class="ant-table-cell"><!---->-<!----></td><td class="ant-table-cell"><!----><!----></td><td title="" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis"></div><!----></td><td class="ant-table-cell"><!----><!----></td><td title="有限责任公司（自然人独资）" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis">有限责任公司（自然人独资）</div><!----></td><td title="租赁和商务服务业" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis">租赁和商务服务业</div><!----></td><td class="ant-table-cell"><!----><!----></td><td class="ant-table-cell"><!---->2021-03-29<!----></td><td class="ant-table-cell"><!---->2025-02-12 16:02:08<!----></td></tr><!----><tr data-row-key="10432440" class="ant-table-row ant-table-row-level-0"><td class="ant-table-cell ant-table-cell-fix-left ant-table-selection-column" style="position: sticky; left: 0px;"><!----><label class="ant-checkbox-wrapper"><span class="ant-checkbox"><input type="checkbox" class="ant-checkbox-input"><span class="ant-checkbox-inner"></span></span><!----></label><!----></td><td class="ant-table-cell ant-table-cell-fix-left ant-table-cell-fix-left-last" style="position: sticky; left: 60px;"><!----><a storeid="$store_1" config="[object Object]" style="margin-right: 8px; display: none;" data-encry-flag="true">_--_5h2DYVH5s_--_北京利***********_--_</a><a storeid="$store_1" config="[object Object]" style="margin-right: 8px;" data-encry-show-flag="true"><span data-encryptor-id="5h2DYVH5s" data-encryptor-flag="false" style="position:relative;display: inline-flex;align-items: center;white-space:nowrap;line-height: initial;width: 100%;">
                        <span class="encryptor-5h2DYVH5s" style="white-space:wrap;overflow-wrap: break-word; max-width:calc(100% - 16px);">北京利***********</span>
                        <i style="width: 16px;height: 16px;display: inline-block; cursor: pointer;" onclick="encryptorPhoneClick(event)">
                            <!--?xml version="1.0" standalone="no"?--><svg class="icon-encryptor" width="16px" height="16.00px" viewBox="0 0 1024 1024" version="1.1" xmlns="http://www.w3.org/2000/svg"><path fill="#e0620d" d="M221.041778 915.057778a79.104 79.104 0 0 1-78.848-78.848V520.817778a79.018667 79.018667 0 0 1 78.848-78.762667h50.830222v-96.711111a231.537778 231.537778 0 0 1 463.047111 0h-57.400889a174.165333 174.165333 0 1 0-348.302222 0v96.711111h475.904a78.563556 78.563556 0 0 1 78.819556 78.762667V836.266667a80.270222 80.270222 0 0 1-79.644445 78.848z m-21.560889-394.24V836.266667a21.589333 21.589333 0 0 0 21.560889 21.475555h584.106666a21.532444 21.532444 0 0 0 21.475556-21.475555V520.817778a21.532444 21.532444 0 0 0-21.475556-21.475556H221.041778a21.589333 21.589333 0 0 0-21.560889 21.475556z m272.355555 186.396444v-78.108444a37.774222 37.774222 0 0 1 38.058667-37.973334 37.290667 37.290667 0 0 1 37.973333 37.973334v78.848a38.599111 38.599111 0 0 1-37.973333 37.233778 37.831111 37.831111 0 0 1-38.030222-37.973334z"></path></svg>
                        </i>
                    </span></a><!----></td><td class="ant-table-cell"><!----><span storeid="$store_1" config="[object Object]" style="margin-right: 8px;">否</span><!----></td><td class="ant-table-cell"><!---->-<!----></td><td class="ant-table-cell"><!---->在营（开业）企业<!----></td><td class="ant-table-cell"><!---->-<!----></td><td class="ant-table-cell"><!----><!----></td><td title="" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis"></div><!----></td><td class="ant-table-cell"><!----><!----></td><td title="有限责任公司(自然人投资或控股)" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis">有限责任公司(自然人投资或控股)</div><!----></td><td title="租赁和商务服务业" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis">租赁和商务服务业</div><!----></td><td class="ant-table-cell"><!----><!----></td><td class="ant-table-cell"><!---->2021-09-26<!----></td><td class="ant-table-cell"><!---->2025-02-12 16:02:01<!----></td></tr><!----><tr data-row-key="10432439" class="ant-table-row ant-table-row-level-0"><td class="ant-table-cell ant-table-cell-fix-left ant-table-selection-column" style="position: sticky; left: 0px;"><!----><label class="ant-checkbox-wrapper"><span class="ant-checkbox"><input type="checkbox" class="ant-checkbox-input"><span class="ant-checkbox-inner"></span></span><!----></label><!----></td><td class="ant-table-cell ant-table-cell-fix-left ant-table-cell-fix-left-last" style="position: sticky; left: 60px;"><!----><a storeid="$store_1" config="[object Object]" style="margin-right: 8px; display: none;" data-encry-flag="true">_--_54Bft9pc7_--_北京商*********_--_</a><a storeid="$store_1" config="[object Object]" style="margin-right: 8px;" data-encry-show-flag="true"><span data-encryptor-id="54Bft9pc7" data-encryptor-flag="false" style="position:relative;display: inline-flex;align-items: center;white-space:nowrap;line-height: initial;width: 100%;">
                        <span class="encryptor-54Bft9pc7" style="white-space:wrap;overflow-wrap: break-word; max-width:calc(100% - 16px);">北京商*********</span>
                        <i style="width: 16px;height: 16px;display: inline-block; cursor: pointer;" onclick="encryptorPhoneClick(event)">
                            <!--?xml version="1.0" standalone="no"?--><svg class="icon-encryptor" width="16px" height="16.00px" viewBox="0 0 1024 1024" version="1.1" xmlns="http://www.w3.org/2000/svg"><path fill="#e0620d" d="M221.041778 915.057778a79.104 79.104 0 0 1-78.848-78.848V520.817778a79.018667 79.018667 0 0 1 78.848-78.762667h50.830222v-96.711111a231.537778 231.537778 0 0 1 463.047111 0h-57.400889a174.165333 174.165333 0 1 0-348.302222 0v96.711111h475.904a78.563556 78.563556 0 0 1 78.819556 78.762667V836.266667a80.270222 80.270222 0 0 1-79.644445 78.848z m-21.560889-394.24V836.266667a21.589333 21.589333 0 0 0 21.560889 21.475555h584.106666a21.532444 21.532444 0 0 0 21.475556-21.475555V520.817778a21.532444 21.532444 0 0 0-21.475556-21.475556H221.041778a21.589333 21.589333 0 0 0-21.560889 21.475556z m272.355555 186.396444v-78.108444a37.774222 37.774222 0 0 1 38.058667-37.973334 37.290667 37.290667 0 0 1 37.973333 37.973334v78.848a38.599111 38.599111 0 0 1-37.973333 37.233778 37.831111 37.831111 0 0 1-38.030222-37.973334z"></path></svg>
                        </i>
                    </span></a><!----></td><td class="ant-table-cell"><!----><span storeid="$store_1" config="[object Object]" style="margin-right: 8px;">否</span><!----></td><td class="ant-table-cell"><!---->-<!----></td><td class="ant-table-cell"><!---->在营（开业）企业<!----></td><td class="ant-table-cell"><!---->-<!----></td><td class="ant-table-cell"><!----><!----></td><td title="" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis"></div><!----></td><td class="ant-table-cell"><!----><!----></td><td title="有限责任公司(自然人独资)" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis">有限责任公司(自然人独资)</div><!----></td><td title="批发和零售业" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis">批发和零售业</div><!----></td><td class="ant-table-cell"><!----><!----></td><td class="ant-table-cell"><!---->2017-03-29<!----></td><td class="ant-table-cell"><!---->2025-02-12 15:57:57<!----></td></tr><!----><tr data-row-key="10432438" class="ant-table-row ant-table-row-level-0"><td class="ant-table-cell ant-table-cell-fix-left ant-table-selection-column" style="position: sticky; left: 0px;"><!----><label class="ant-checkbox-wrapper"><span class="ant-checkbox"><input type="checkbox" class="ant-checkbox-input"><span class="ant-checkbox-inner"></span></span><!----></label><!----></td><td class="ant-table-cell ant-table-cell-fix-left ant-table-cell-fix-left-last" style="position: sticky; left: 60px;"><!----><a storeid="$store_1" config="[object Object]" style="margin-right: 8px; display: none;" data-encry-flag="true">_--_5ZADl9qcy_--_北京赛***********_--_</a><a storeid="$store_1" config="[object Object]" style="margin-right: 8px;" data-encry-show-flag="true"><span data-encryptor-id="5ZADl9qcy" data-encryptor-flag="false" style="position:relative;display: inline-flex;align-items: center;white-space:nowrap;line-height: initial;width: 100%;">
                        <span class="encryptor-5ZADl9qcy" style="white-space:wrap;overflow-wrap: break-word; max-width:calc(100% - 16px);">北京赛***********</span>
                        <i style="width: 16px;height: 16px;display: inline-block; cursor: pointer;" onclick="encryptorPhoneClick(event)">
                            <!--?xml version="1.0" standalone="no"?--><svg class="icon-encryptor" width="16px" height="16.00px" viewBox="0 0 1024 1024" version="1.1" xmlns="http://www.w3.org/2000/svg"><path fill="#e0620d" d="M221.041778 915.057778a79.104 79.104 0 0 1-78.848-78.848V520.817778a79.018667 79.018667 0 0 1 78.848-78.762667h50.830222v-96.711111a231.537778 231.537778 0 0 1 463.047111 0h-57.400889a174.165333 174.165333 0 1 0-348.302222 0v96.711111h475.904a78.563556 78.563556 0 0 1 78.819556 78.762667V836.266667a80.270222 80.270222 0 0 1-79.644445 78.848z m-21.560889-394.24V836.266667a21.589333 21.589333 0 0 0 21.560889 21.475555h584.106666a21.532444 21.532444 0 0 0 21.475556-21.475555V520.817778a21.532444 21.532444 0 0 0-21.475556-21.475556H221.041778a21.589333 21.589333 0 0 0-21.560889 21.475556z m272.355555 186.396444v-78.108444a37.774222 37.774222 0 0 1 38.058667-37.973334 37.290667 37.290667 0 0 1 37.973333 37.973334v78.848a38.599111 38.599111 0 0 1-37.973333 37.233778 37.831111 37.831111 0 0 1-38.030222-37.973334z"></path></svg>
                        </i>
                    </span></a><!----></td><td class="ant-table-cell"><!----><span storeid="$store_1" config="[object Object]" style="margin-right: 8px;">否</span><!----></td><td class="ant-table-cell"><!---->-<!----></td><td class="ant-table-cell"><!---->在营（开业）企业<!----></td><td class="ant-table-cell"><!---->-<!----></td><td class="ant-table-cell"><!----><!----></td><td title="" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis"></div><!----></td><td class="ant-table-cell"><!----><!----></td><td title="有限责任公司(自然人投资或控股)" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis">有限责任公司(自然人投资或控股)</div><!----></td><td title="科学研究和技术服务业" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis">科学研究和技术服务业</div><!----></td><td class="ant-table-cell"><!----><!----></td><td class="ant-table-cell"><!---->2023-09-14<!----></td><td class="ant-table-cell"><!---->2025-02-12 15:57:53<!----></td></tr><!----><tr data-row-key="10432437" class="ant-table-row ant-table-row-level-0"><td class="ant-table-cell ant-table-cell-fix-left ant-table-selection-column" style="position: sticky; left: 0px;"><!----><label class="ant-checkbox-wrapper"><span class="ant-checkbox"><input type="checkbox" class="ant-checkbox-input"><span class="ant-checkbox-inner"></span></span><!----></label><!----></td><td class="ant-table-cell ant-table-cell-fix-left ant-table-cell-fix-left-last" style="position: sticky; left: 60px;"><!----><a storeid="$store_1" config="[object Object]" style="margin-right: 8px; display: none;" data-encry-flag="true">_--_5QgVTHLk9_--_云南一**********_--_</a><a storeid="$store_1" config="[object Object]" style="margin-right: 8px;" data-encry-show-flag="true"><span data-encryptor-id="5QgVTHLk9" data-encryptor-flag="false" style="position:relative;display: inline-flex;align-items: center;white-space:nowrap;line-height: initial;width: 100%;">
                        <span class="encryptor-5QgVTHLk9" style="white-space:wrap;overflow-wrap: break-word; max-width:calc(100% - 16px);">云南一**********</span>
                        <i style="width: 16px;height: 16px;display: inline-block; cursor: pointer;" onclick="encryptorPhoneClick(event)">
                            <!--?xml version="1.0" standalone="no"?--><svg class="icon-encryptor" width="16px" height="16.00px" viewBox="0 0 1024 1024" version="1.1" xmlns="http://www.w3.org/2000/svg"><path fill="#e0620d" d="M221.041778 915.057778a79.104 79.104 0 0 1-78.848-78.848V520.817778a79.018667 79.018667 0 0 1 78.848-78.762667h50.830222v-96.711111a231.537778 231.537778 0 0 1 463.047111 0h-57.400889a174.165333 174.165333 0 1 0-348.302222 0v96.711111h475.904a78.563556 78.563556 0 0 1 78.819556 78.762667V836.266667a80.270222 80.270222 0 0 1-79.644445 78.848z m-21.560889-394.24V836.266667a21.589333 21.589333 0 0 0 21.560889 21.475555h584.106666a21.532444 21.532444 0 0 0 21.475556-21.475555V520.817778a21.532444 21.532444 0 0 0-21.475556-21.475556H221.041778a21.589333 21.589333 0 0 0-21.560889 21.475556z m272.355555 186.396444v-78.108444a37.774222 37.774222 0 0 1 38.058667-37.973334 37.290667 37.290667 0 0 1 37.973333 37.973334v78.848a38.599111 38.599111 0 0 1-37.973333 37.233778 37.831111 37.831111 0 0 1-38.030222-37.973334z"></path></svg>
                        </i>
                    </span></a><!----></td><td class="ant-table-cell"><!----><span storeid="$store_1" config="[object Object]" style="margin-right: 8px;">否</span><!----></td><td class="ant-table-cell"><!---->-<!----></td><td class="ant-table-cell"><!---->在营（开业）企业<!----></td><td class="ant-table-cell"><!---->-<!----></td><td class="ant-table-cell"><!----><!----></td><td title="" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis"></div><!----></td><td class="ant-table-cell"><!----><!----></td><td title="有限责任公司(自然人独资)" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis">有限责任公司(自然人独资)</div><!----></td><td title="科学研究和技术服务业" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis">科学研究和技术服务业</div><!----></td><td class="ant-table-cell"><!----><!----></td><td class="ant-table-cell"><!---->2022-12-06<!----></td><td class="ant-table-cell"><!---->2025-02-12 15:57:49<!----></td></tr><!----><tr data-row-key="10432436" class="ant-table-row ant-table-row-level-0"><td class="ant-table-cell ant-table-cell-fix-left ant-table-selection-column" style="position: sticky; left: 0px;"><!----><label class="ant-checkbox-wrapper"><span class="ant-checkbox"><input type="checkbox" class="ant-checkbox-input"><span class="ant-checkbox-inner"></span></span><!----></label><!----></td><td class="ant-table-cell ant-table-cell-fix-left ant-table-cell-fix-left-last" style="position: sticky; left: 60px;"><!----><a storeid="$store_1" config="[object Object]" style="margin-right: 8px; display: none;" data-encry-flag="true">_--_5uh97sjYS_--_蜂鸟互********_--_</a><a storeid="$store_1" config="[object Object]" style="margin-right: 8px;" data-encry-show-flag="true"><span data-encryptor-id="5uh97sjYS" data-encryptor-flag="false" style="position:relative;display: inline-flex;align-items: center;white-space:nowrap;line-height: initial;width: 100%;">
                        <span class="encryptor-5uh97sjYS" style="white-space:wrap;overflow-wrap: break-word; max-width:calc(100% - 16px);">蜂鸟互********</span>
                        <i style="width: 16px;height: 16px;display: inline-block; cursor: pointer;" onclick="encryptorPhoneClick(event)">
                            <!--?xml version="1.0" standalone="no"?--><svg class="icon-encryptor" width="16px" height="16.00px" viewBox="0 0 1024 1024" version="1.1" xmlns="http://www.w3.org/2000/svg"><path fill="#e0620d" d="M221.041778 915.057778a79.104 79.104 0 0 1-78.848-78.848V520.817778a79.018667 79.018667 0 0 1 78.848-78.762667h50.830222v-96.711111a231.537778 231.537778 0 0 1 463.047111 0h-57.400889a174.165333 174.165333 0 1 0-348.302222 0v96.711111h475.904a78.563556 78.563556 0 0 1 78.819556 78.762667V836.266667a80.270222 80.270222 0 0 1-79.644445 78.848z m-21.560889-394.24V836.266667a21.589333 21.589333 0 0 0 21.560889 21.475555h584.106666a21.532444 21.532444 0 0 0 21.475556-21.475555V520.817778a21.532444 21.532444 0 0 0-21.475556-21.475556H221.041778a21.589333 21.589333 0 0 0-21.560889 21.475556z m272.355555 186.396444v-78.108444a37.774222 37.774222 0 0 1 38.058667-37.973334 37.290667 37.290667 0 0 1 37.973333 37.973334v78.848a38.599111 38.599111 0 0 1-37.973333 37.233778 37.831111 37.831111 0 0 1-38.030222-37.973334z"></path></svg>
                        </i>
                    </span></a><!----></td><td class="ant-table-cell"><!----><span storeid="$store_1" config="[object Object]" style="margin-right: 8px;">否</span><!----></td><td class="ant-table-cell"><!---->-<!----></td><td class="ant-table-cell"><!---->在营（开业）企业<!----></td><td class="ant-table-cell"><!---->-<!----></td><td class="ant-table-cell"><!---->天使轮<!----></td><td title="" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis"></div><!----></td><td class="ant-table-cell"><!----><!----></td><td title="有限责任公司(港澳台法人独资)" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis">有限责任公司(港澳台法人独资)</div><!----></td><td title="科学研究和技术服务业" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis">科学研究和技术服务业</div><!----></td><td class="ant-table-cell"><!----><!----></td><td class="ant-table-cell"><!---->2018-02-07<!----></td><td class="ant-table-cell"><!---->2025-02-12 15:57:44<!----></td></tr><!----><tr data-row-key="10432435" class="ant-table-row ant-table-row-level-0"><td class="ant-table-cell ant-table-cell-fix-left ant-table-selection-column" style="position: sticky; left: 0px;"><!----><label class="ant-checkbox-wrapper"><span class="ant-checkbox"><input type="checkbox" class="ant-checkbox-input"><span class="ant-checkbox-inner"></span></span><!----></label><!----></td><td class="ant-table-cell ant-table-cell-fix-left ant-table-cell-fix-left-last" style="position: sticky; left: 60px;"><!----><a storeid="$store_1" config="[object Object]" style="margin-right: 8px; display: none;" data-encry-flag="true">_--_59t2m3iBx_--_北京京************_--_</a><a storeid="$store_1" config="[object Object]" style="margin-right: 8px;" data-encry-show-flag="true"><span data-encryptor-id="59t2m3iBx" data-encryptor-flag="false" style="position:relative;display: inline-flex;align-items: center;white-space:nowrap;line-height: initial;width: 100%;">
                        <span class="encryptor-59t2m3iBx" style="white-space:wrap;overflow-wrap: break-word; max-width:calc(100% - 16px);">北京京************</span>
                        <i style="width: 16px;height: 16px;display: inline-block; cursor: pointer;" onclick="encryptorPhoneClick(event)">
                            <!--?xml version="1.0" standalone="no"?--><svg class="icon-encryptor" width="16px" height="16.00px" viewBox="0 0 1024 1024" version="1.1" xmlns="http://www.w3.org/2000/svg"><path fill="#e0620d" d="M221.041778 915.057778a79.104 79.104 0 0 1-78.848-78.848V520.817778a79.018667 79.018667 0 0 1 78.848-78.762667h50.830222v-96.711111a231.537778 231.537778 0 0 1 463.047111 0h-57.400889a174.165333 174.165333 0 1 0-348.302222 0v96.711111h475.904a78.563556 78.563556 0 0 1 78.819556 78.762667V836.266667a80.270222 80.270222 0 0 1-79.644445 78.848z m-21.560889-394.24V836.266667a21.589333 21.589333 0 0 0 21.560889 21.475555h584.106666a21.532444 21.532444 0 0 0 21.475556-21.475555V520.817778a21.532444 21.532444 0 0 0-21.475556-21.475556H221.041778a21.589333 21.589333 0 0 0-21.560889 21.475556z m272.355555 186.396444v-78.108444a37.774222 37.774222 0 0 1 38.058667-37.973334 37.290667 37.290667 0 0 1 37.973333 37.973334v78.848a38.599111 38.599111 0 0 1-37.973333 37.233778 37.831111 37.831111 0 0 1-38.030222-37.973334z"></path></svg>
                        </i>
                    </span></a><!----></td><td class="ant-table-cell"><!----><span storeid="$store_1" config="[object Object]" style="margin-right: 8px;">否</span><!----></td><td class="ant-table-cell"><!---->-<!----></td><td class="ant-table-cell"><!---->在营（开业）企业<!----></td><td class="ant-table-cell"><!---->-<!----></td><td class="ant-table-cell"><!----><!----></td><td title="" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis"></div><!----></td><td class="ant-table-cell"><!----><!----></td><td title="有限责任公司(自然人投资或控股)" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis">有限责任公司(自然人投资或控股)</div><!----></td><td title="租赁和商务服务业" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis">租赁和商务服务业</div><!----></td><td class="ant-table-cell"><!----><!----></td><td class="ant-table-cell"><!---->2022-09-18<!----></td><td class="ant-table-cell"><!---->2025-02-12 15:57:36<!----></td></tr><!----><tr data-row-key="10432434" class="ant-table-row ant-table-row-level-0"><td class="ant-table-cell ant-table-cell-fix-left ant-table-selection-column" style="position: sticky; left: 0px;"><!----><label class="ant-checkbox-wrapper"><span class="ant-checkbox"><input type="checkbox" class="ant-checkbox-input"><span class="ant-checkbox-inner"></span></span><!----></label><!----></td><td class="ant-table-cell ant-table-cell-fix-left ant-table-cell-fix-left-last" style="position: sticky; left: 60px;"><!----><a storeid="$store_1" config="[object Object]" style="margin-right: 8px; display: none;" data-encry-flag="true">_--_5x0Yn3Mbo_--_北京晟*********_--_</a><a storeid="$store_1" config="[object Object]" style="margin-right: 8px;" data-encry-show-flag="true"><span data-encryptor-id="5x0Yn3Mbo" data-encryptor-flag="false" style="position:relative;display: inline-flex;align-items: center;white-space:nowrap;line-height: initial;width: 100%;">
                        <span class="encryptor-5x0Yn3Mbo" style="white-space:wrap;overflow-wrap: break-word; max-width:calc(100% - 16px);">北京晟*********</span>
                        <i style="width: 16px;height: 16px;display: inline-block; cursor: pointer;" onclick="encryptorPhoneClick(event)">
                            <!--?xml version="1.0" standalone="no"?--><svg class="icon-encryptor" width="16px" height="16.00px" viewBox="0 0 1024 1024" version="1.1" xmlns="http://www.w3.org/2000/svg"><path fill="#e0620d" d="M221.041778 915.057778a79.104 79.104 0 0 1-78.848-78.848V520.817778a79.018667 79.018667 0 0 1 78.848-78.762667h50.830222v-96.711111a231.537778 231.537778 0 0 1 463.047111 0h-57.400889a174.165333 174.165333 0 1 0-348.302222 0v96.711111h475.904a78.563556 78.563556 0 0 1 78.819556 78.762667V836.266667a80.270222 80.270222 0 0 1-79.644445 78.848z m-21.560889-394.24V836.266667a21.589333 21.589333 0 0 0 21.560889 21.475555h584.106666a21.532444 21.532444 0 0 0 21.475556-21.475555V520.817778a21.532444 21.532444 0 0 0-21.475556-21.475556H221.041778a21.589333 21.589333 0 0 0-21.560889 21.475556z m272.355555 186.396444v-78.108444a37.774222 37.774222 0 0 1 38.058667-37.973334 37.290667 37.290667 0 0 1 37.973333 37.973334v78.848a38.599111 38.599111 0 0 1-37.973333 37.233778 37.831111 37.831111 0 0 1-38.030222-37.973334z"></path></svg>
                        </i>
                    </span></a><!----></td><td class="ant-table-cell"><!----><span storeid="$store_1" config="[object Object]" style="margin-right: 8px;">否</span><!----></td><td class="ant-table-cell"><!---->-<!----></td><td class="ant-table-cell"><!---->在营（开业）企业<!----></td><td class="ant-table-cell"><!---->-<!----></td><td class="ant-table-cell"><!----><!----></td><td title="" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis"></div><!----></td><td class="ant-table-cell"><!----><!----></td><td title="其他有限责任公司" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis">其他有限责任公司</div><!----></td><td title="科学研究和技术服务业" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis">科学研究和技术服务业</div><!----></td><td class="ant-table-cell"><!---->2022-06-29 16:03:57<!----></td><td class="ant-table-cell"><!---->2014-04-08<!----></td><td class="ant-table-cell"><!---->2025-02-12 15:57:27<!----></td></tr><!----><tr data-row-key="10432433" class="ant-table-row ant-table-row-level-0"><td class="ant-table-cell ant-table-cell-fix-left ant-table-selection-column" style="position: sticky; left: 0px;"><!----><label class="ant-checkbox-wrapper"><span class="ant-checkbox"><input type="checkbox" class="ant-checkbox-input"><span class="ant-checkbox-inner"></span></span><!----></label><!----></td><td class="ant-table-cell ant-table-cell-fix-left ant-table-cell-fix-left-last" style="position: sticky; left: 60px;"><!----><a storeid="$store_1" config="[object Object]" style="margin-right: 8px; display: none;" data-encry-flag="true">_--_5eOLnIXtT_--_北京极***********_--_</a><a storeid="$store_1" config="[object Object]" style="margin-right: 8px;" data-encry-show-flag="true"><span data-encryptor-id="5eOLnIXtT" data-encryptor-flag="false" style="position:relative;display: inline-flex;align-items: center;white-space:nowrap;line-height: initial;width: 100%;">
                        <span class="encryptor-5eOLnIXtT" style="white-space:wrap;overflow-wrap: break-word; max-width:calc(100% - 16px);">北京极***********</span>
                        <i style="width: 16px;height: 16px;display: inline-block; cursor: pointer;" onclick="encryptorPhoneClick(event)">
                            <!--?xml version="1.0" standalone="no"?--><svg class="icon-encryptor" width="16px" height="16.00px" viewBox="0 0 1024 1024" version="1.1" xmlns="http://www.w3.org/2000/svg"><path fill="#e0620d" d="M221.041778 915.057778a79.104 79.104 0 0 1-78.848-78.848V520.817778a79.018667 79.018667 0 0 1 78.848-78.762667h50.830222v-96.711111a231.537778 231.537778 0 0 1 463.047111 0h-57.400889a174.165333 174.165333 0 1 0-348.302222 0v96.711111h475.904a78.563556 78.563556 0 0 1 78.819556 78.762667V836.266667a80.270222 80.270222 0 0 1-79.644445 78.848z m-21.560889-394.24V836.266667a21.589333 21.589333 0 0 0 21.560889 21.475555h584.106666a21.532444 21.532444 0 0 0 21.475556-21.475555V520.817778a21.532444 21.532444 0 0 0-21.475556-21.475556H221.041778a21.589333 21.589333 0 0 0-21.560889 21.475556z m272.355555 186.396444v-78.108444a37.774222 37.774222 0 0 1 38.058667-37.973334 37.290667 37.290667 0 0 1 37.973333 37.973334v78.848a38.599111 38.599111 0 0 1-37.973333 37.233778 37.831111 37.831111 0 0 1-38.030222-37.973334z"></path></svg>
                        </i>
                    </span></a><!----></td><td class="ant-table-cell"><!----><span storeid="$store_1" config="[object Object]" style="margin-right: 8px;">否</span><!----></td><td class="ant-table-cell"><!---->-<!----></td><td class="ant-table-cell"><!---->在营（开业）企业<!----></td><td class="ant-table-cell"><!---->-<!----></td><td class="ant-table-cell"><!----><!----></td><td title="" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis"></div><!----></td><td class="ant-table-cell"><!----><!----></td><td title="有限责任公司(自然人独资)" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis">有限责任公司(自然人独资)</div><!----></td><td title="科学研究和技术服务业" class="ant-table-cell ant-table-cell-ellipsis"><!----><div class="table-ellipsis">科学研究和技术服务业</div><!----></td><td class="ant-table-cell"><!----><!----></td><td class="ant-table-cell"><!---->2023-04-03<!----></td><td class="ant-table-cell"><!---->2025-02-08 11:06:47<!----></td></tr><!----></tbody><tfoot class="ant-table-summary"><!----></tfoot></table></div><!----><!----></div><!----></div></div></div></div><div class="ant-pro-table-page"><ul unselectable="on" class="ant-pagination"><li class="ant-pagination-total-text">总数：239 </li><li title="上一页" class="ant-pagination-prev ant-pagination-disabled" aria-disabled="true"><button class="ant-pagination-item-link" type="button" tabindex="-1" disabled=""><span role="img" aria-label="left" class="anticon anticon-left"><svg focusable="false" class="" data-icon="left" width="1em" height="1em" fill="currentColor" aria-hidden="true" viewBox="64 64 896 896"><path d="M724 218.3V141c0-6.7-7.7-10.4-12.9-6.3L260.3 486.8a31.86 31.86 0 000 50.3l450.8 352.1c5.3 4.1 12.9.4 12.9-6.3v-77.3c0-4.9-2.3-9.6-6.1-12.6l-360-281 360-281.1c3.8-3 6.1-7.7 6.1-12.6z"></path></svg></span></button></li><li title="1" tabindex="0" class="ant-pagination-item ant-pagination-item-1 ant-pagination-item-active"><a rel="nofollow">1</a></li><li title="2" tabindex="0" class="ant-pagination-item ant-pagination-item-2"><a rel="nofollow">2</a></li><li title="3" tabindex="0" class="ant-pagination-item ant-pagination-item-3"><a rel="nofollow">3</a></li><li title="4" tabindex="0" class="ant-pagination-item ant-pagination-item-4"><a rel="nofollow">4</a></li><li title="5" tabindex="0" class="ant-pagination-item ant-pagination-item-5 ant-pagination-item-before-jump-next"><a rel="nofollow">5</a></li><li title="向后 5 页" tabindex="0" class="ant-pagination-jump-next ant-pagination-jump-next-custom-icon"><a rel="nofollow" class="ant-pagination-item-link"><div class="ant-pagination-item-container"><span role="img" aria-label="double-right" class="anticon anticon-double-right ant-pagination-item-link-icon"><svg focusable="false" class="" data-icon="double-right" width="1em" height="1em" fill="currentColor" aria-hidden="true" viewBox="64 64 896 896"><path d="M533.2 492.3L277.9 166.1c-3-3.9-7.7-6.1-12.6-6.1H188c-6.7 0-10.4 7.7-6.3 12.9L447.1 512 181.7 851.1A7.98 7.98 0 00188 864h77.3c4.9 0 9.6-2.3 12.6-6.1l255.3-326.1c9.1-11.7 9.1-27.9 0-39.5zm304 0L581.9 166.1c-3-3.9-7.7-6.1-12.6-6.1H492c-6.7 0-10.4 7.7-6.3 12.9L751.1 512 485.7 851.1A7.98 7.98 0 00492 864h77.3c4.9 0 9.6-2.3 12.6-6.1l255.3-326.1c9.1-11.7 9.1-27.9 0-39.5z"></path></svg></span><span class="ant-pagination-item-ellipsis">•••</span></div></a></li><li title="12" tabindex="0" class="ant-pagination-item ant-pagination-item-12"><a rel="nofollow">12</a></li><li title="下一页" class="ant-pagination-next" aria-disabled="false" tabindex="0"><button class="ant-pagination-item-link" type="button" tabindex="-1"><span role="img" aria-label="right" class="anticon anticon-right"><svg focusable="false" class="" data-icon="right" width="1em" height="1em" fill="currentColor" aria-hidden="true" viewBox="64 64 896 896"><path d="M765.7 486.8L314.9 134.7A7.97 7.97 0 00302 141v77.3c0 4.9 2.3 9.6 6.1 12.6l360 281.1-360 281.1c-3.9 3-6.1 7.7-6.1 12.6V883c0 6.7 7.7 10.4 12.9 6.3l450.8-352.1a31.96 31.96 0 000-50.4z"></path></svg></span></button></li><li class="ant-pagination-options"><div class="ant-select ant-pagination-options-size-changer ant-select-single ant-select-show-arrow"><!----><!----><div class="ant-select-selector"><span class="ant-select-selection-search"><input type="search" id="rc_select_8" autocomplete="off" class="ant-select-selection-search-input" role="combobox" aria-haspopup="listbox" aria-owns="rc_select_8_list" aria-autocomplete="list" aria-controls="rc_select_8_list" aria-activedescendant="rc_select_8_list_0" readonly="" unselectable="on" value="" style="opacity: 0;"></span><span class="ant-select-selection-item">20 条/页</span><!----></div><span class="ant-select-arrow" unselectable="on" aria-hidden="true" style="user-select: none;"><span role="img" aria-label="down" class="anticon anticon-down ant-select-suffix"><svg focusable="false" class="" data-icon="down" width="1em" height="1em" fill="currentColor" aria-hidden="true" viewBox="64 64 896 896"><path d="M884 256h-75c-5.1 0-9.9 2.5-12.9 6.6L512 654.2 227.9 262.6c-3-4.1-7.8-6.6-12.9-6.6h-75c-6.5 0-10.3 7.4-6.5 12.7l352.6 486.1c12.8 17.6 39 17.6 51.7 0l352.6-486.1c3.9-5.3.1-12.7-6.4-12.7z"></path></svg></span></span><!----></div><!----></li></ul></div></div></div><div style="margin-bottom: 16px;"><!----></div><div style="margin-bottom: 16px;"><!----><!----></div></div></div></div></div></div></div></div></div><div class="pro-layout-footer"><div class="layout-footer"> Powered by Edianzu RD Center 本系统由易点云研发中心打造 <div class="people-info"><span> 产品负责： <a href="dingtalk://dingtalkclient/action/sendmsg?dingtalk_id=shiyingnina" style="text-decoration: none;"><div class="dingding-icon"><img src="data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAABwAAAAcCAYAAAByDd+UAAAAAXNSR0IArs4c6QAAA+1JREFUSEu9lktMXFUYx3/n3plhChPAUgappYIBxBbSgAXfKdqoUaLGbhqNG6N24abFpMFFdWOaVFMfceMjRpO6MF2YWE20xNRWpaC1RtpIFdpaBIaWCikwHWAe9x5z7uDMXObOzK0mnt3cOef8vsf/+74jZucjkv9xiWsBLiZgNgpzUYFPgzI/lBdJdOHe4oLAuSj0TwoGLwvG5rNv9ntgY4WkrUrSWiUpxM4JjBrQe0HjyJggZrjz4IYAbGs02VCRO0uOwJklwbuDGhNhd6CVux6qkzxabzoezgJeXoD9P+mU+wU+Hc5f+Xea6qiWPN2cDbUBlShe+1Hn0gJsrdN4ptXL8IzJl2cNTk6aXCtaeam8zVw24IEhjYHJZNo3VAr23ONL7Z2KSA6fMzg2aqDy63b1dJjUlqWhKWDoKuwd0FNeeDV4p8tHsdeuu4W4tKDfjJpMhgv73HidpHtzOrQp4Ee/apy4aL/8qRadhxs8OZ35fdrk6KjBDxMmcWeNWGd3t5vcVJ40zgIaEnYf01E5tMUb6GrQua9O5/pA7gqLxCTHx02+/sMg5OD1/bWSbQ1JiyzgyBXBmye1LE8aVwsLNjJjoglorNBoX6tR5HGGSymtUH/4S8ImsOoSePnOZOItYH9I8PGZbGBlMbz1oA8hkoBwVDI2J62WFixRZeMM3vt9jKG/0vlVenh7awbwqwuCz89lAxXk+c0e7l6vuxUl0YRkZ2+M+aj9yOudBsXeZQ97RwWfnXUGqk27bvPSHHT+f6Ulh4YTHBzKrps37jVY5VkG/jwl+OB0/guDJdAS1Kgp1VhfJlhXKgj47CFV4tnVGyMSt5tR4oP9WzJC+uecYN+J/MAdbR46a/OH9uBQgkPD2d7dWCZ5sSNDpapz9Hyr5+0gqq923+5lU5WzYbNLku7emOMdnTUm25sy6lAF4JPfBN9N5PdSlcZdNSqswlKrV4fn2rxW/L4YSdA3ZhKOSWaX7CF96Q6DtYHkt1SnmbwKrwy4V6M6vH2jzmM3pztR3JDsORpnfD5dEg3lkhfaHVqbusCpveWrh50dHprWaJQWYdXqgVMJDp9P51BJSsHql9uazUP1Q+VynxpPEddlR8AH73X5OD0lebXfLs/HG0weqM0znhTmYiQ5gBdWSDuXCbdWazzb6qHniL3YW4OSHZsKDOB/Lp1eFLx/SmPcxRPjyWadM9OSwUvpy9XQfaTedHxQ5XxEqXHz6Yigb0JDTZNcS6lWTQq1VvslTzSZNFfm3l/wmRiOwfGQoC8kmFnMbtbqyy0Vki3rJC3B//BMdLJRzcvpRVCvOr8Oa1YlvVL16XYV9NDtRW73/Q13Vc2UZ/hBEgAAAABJRU5ErkJggg==" alt="">国仕英 </div></a></span><span style="margin-left: 24px;"> 技术负责： <a href="dingtalk://dingtalkclient/action/sendmsg?dingtalk_id=j8mlr9g" style="text-decoration: none;"><div class="dingding-icon"><img src="data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAABwAAAAcCAYAAAByDd+UAAAAAXNSR0IArs4c6QAAA+1JREFUSEu9lktMXFUYx3/n3plhChPAUgappYIBxBbSgAXfKdqoUaLGbhqNG6N24abFpMFFdWOaVFMfceMjRpO6MF2YWE20xNRWpaC1RtpIFdpaBIaWCikwHWAe9x5z7uDMXObOzK0mnt3cOef8vsf/+74jZucjkv9xiWsBLiZgNgpzUYFPgzI/lBdJdOHe4oLAuSj0TwoGLwvG5rNv9ntgY4WkrUrSWiUpxM4JjBrQe0HjyJggZrjz4IYAbGs02VCRO0uOwJklwbuDGhNhd6CVux6qkzxabzoezgJeXoD9P+mU+wU+Hc5f+Xea6qiWPN2cDbUBlShe+1Hn0gJsrdN4ptXL8IzJl2cNTk6aXCtaeam8zVw24IEhjYHJZNo3VAr23ONL7Z2KSA6fMzg2aqDy63b1dJjUlqWhKWDoKuwd0FNeeDV4p8tHsdeuu4W4tKDfjJpMhgv73HidpHtzOrQp4Ee/apy4aL/8qRadhxs8OZ35fdrk6KjBDxMmcWeNWGd3t5vcVJ40zgIaEnYf01E5tMUb6GrQua9O5/pA7gqLxCTHx02+/sMg5OD1/bWSbQ1JiyzgyBXBmye1LE8aVwsLNjJjoglorNBoX6tR5HGGSymtUH/4S8ImsOoSePnOZOItYH9I8PGZbGBlMbz1oA8hkoBwVDI2J62WFixRZeMM3vt9jKG/0vlVenh7awbwqwuCz89lAxXk+c0e7l6vuxUl0YRkZ2+M+aj9yOudBsXeZQ97RwWfnXUGqk27bvPSHHT+f6Ulh4YTHBzKrps37jVY5VkG/jwl+OB0/guDJdAS1Kgp1VhfJlhXKgj47CFV4tnVGyMSt5tR4oP9WzJC+uecYN+J/MAdbR46a/OH9uBQgkPD2d7dWCZ5sSNDpapz9Hyr5+0gqq923+5lU5WzYbNLku7emOMdnTUm25sy6lAF4JPfBN9N5PdSlcZdNSqswlKrV4fn2rxW/L4YSdA3ZhKOSWaX7CF96Q6DtYHkt1SnmbwKrwy4V6M6vH2jzmM3pztR3JDsORpnfD5dEg3lkhfaHVqbusCpveWrh50dHprWaJQWYdXqgVMJDp9P51BJSsHql9uazUP1Q+VynxpPEddlR8AH73X5OD0lebXfLs/HG0weqM0znhTmYiQ5gBdWSDuXCbdWazzb6qHniL3YW4OSHZsKDOB/Lp1eFLx/SmPcxRPjyWadM9OSwUvpy9XQfaTedHxQ5XxEqXHz6Yigb0JDTZNcS6lWTQq1VvslTzSZNFfm3l/wmRiOwfGQoC8kmFnMbtbqyy0Vki3rJC3B//BMdLJRzcvpRVCvOr8Oa1YlvVL16XYV9NDtRW73/Q13Vc2UZ/hBEgAAAABJRU5ErkJggg==" alt="">赵晓涛 </div></a></span></div></div></div></main></section></section></div>
    
    <script src="https://g.alicdn.com/dingding/h5-dingtalk-login/0.21.0/ddlogin.js"></script>
    <script type="text/javascript"></script>
  

<div aria-hidden="true" style="display: none;"><!----><!----><!----><!----><!----><!----><!----><!----><!----><!----><!----><!----></div><style></style><div id="vc-tooltip" style="position: absolute; background: rgba(0, 0, 0, 0.75); border-radius: 2px; max-width: 280px; color: rgb(255, 255, 255); font-size: 14px; display: none; padding: 6px 8px; text-align: left; box-shadow: rgba(0, 0, 0, 0.12) 0px 3px 6px -4px, rgba(0, 0, 0, 0.08) 0px 6px 16px, rgba(0, 0, 0, 0.05) 0px 9px 28px 8px; z-index: 9999;"><i style="width: 0px; height: 0px; position: absolute; left: 45%; top: -8px; border-width: 4px; border-style: solid; border-color: transparent transparent rgba(0, 0, 0, 0.75); border-image: initial;"></i><div id="vc-tooltip-content"></div></div></body><div id="immersive-translate-popup" style="all: initial"></div></html>
    """

    # 将JSON字符串解析为Python对象
    data = json.loads(json_data)

    # 递归替换加密数据为解密后的数据
    decrypted_data = decryptor.replace_encrypted_values(data)
    # decrypted_data = decryptor.replace_encrypted_values(html_content)

    # 打印解密后的数据
    print(json.dumps(decrypted_data, ensure_ascii=False, indent=4))
