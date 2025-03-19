# TestDataGenerator - 自动化测试变量生成库

**TestDataGenerator** 是一个基于 Python 的测试数据生成工具，旨在通过简单的标签调用（如 **@name**、**@text(200)**）生成各种常见的测试变量。默认优先支持中国相关数据（中文姓名、中国手机号等），同时支持灵活的参数配置。

## 特性

* **简单调用**：支持 **@text(200)** 和 **@text(length=200)** 两种参数格式。
* **默认中国优先**：姓名、地址、手机号等默认生成中国格式数据。
* **丰富方法**：提供 25 个内置方法，覆盖常见测试场景。
* **可扩展**：基于静态方法设计，便于添加自定义功能。

| 标签            | 功能描述                   | 参数                                                       | 默认示例                                     |
| --------------- | -------------------------- | ---------------------------------------------------------- | -------------------------------------------- |
| **@name**       | 生成随机姓名               | **lang**（语言，默认**'zh\_CN'**）                         | 张伟                                         |
| **@email**      | 生成随机邮箱               | **domain**（域名，默认**'test.com'**）                     | [zhangwei@test.com](mailto:zhangwei@163.com) |
| **@phone**      | 生成随机手机号             | **country**（国家，默认**'cn'**）                          | 13812345678                                  |
| **@address**    | 生成随机地址               | **lang**（语言，默认**'zh\_CN'**）                         | 北京市朝阳区建国路88号                       |
| **@date**       | 生成当前日期               | **format**（格式，默认**'%Y-%m-%d'**）                     | 2025-03-18                                   |
| **@time**       | 生成当前时间               | **format**（格式，默认**'%H:%M:%S'**）                     | 14:35:22                                     |
| **@datetime**   | 生成当前日期时间           | **format**（默认**'%Y-%m-%d %H:%M:%S'**）                  | 2025-03-18 14:35:22                          |
| **@number**     | 生成随机整数               | **min**（最小值，默认**0**）**max**（最大值，默认**100**） | 42                                           |
| **@text**       | 生成随机文本               | **length**（长度，默认**50**）                             | 这是一段随机生成的文本                       |
| **@id**         | 生成随机UUID               | 无                                                         | 550e8400-e29b-41d4-a716...                   |
| **@ip**         | 生成随机IP地址             | 无                                                         | 192.168.1.1                                  |
| **@url**        | 生成随机URL                | **protocol**（协议，默认**'http'**）                       | [http://example.com](http://example.com)     |
| **@company**    | 生成随机公司名称           | **lang**（语言，默认**'zh\_CN'**）                         | 北京科技有限公司                             |
| **@username**   | 生成随机用户名             | **length**（长度，默认**8**）                              | zhangwei                                     |
| **@password**   | 生成随机密码               | **length**（长度，默认**12**）                             | Ab12#cd\$efgh                                |
| **@idcard**     | 生成中国身份证号           | 无                                                         | 11010119900307891X                           |
| **@landline**   | 生成中国座机号             | **area**（区号，默认随机）                                 | 010-12345678                                 |
| **@job**        | 生成随机职业               | **lang**（语言，默认**'zh\_CN'**）                         | 软件工程师                                   |
| **@creditcard** | 生成随机信用卡号           | **type**（卡类型，默认随机）                               | 4532015119801234                             |
| **@city**       | 生成随机城市名             | **lang**（语言，默认**'zh\_CN'**）                         | 上海市                                       |
| **@province**   | 生成随机省份名             | **lang**（语言，默认**'zh\_CN'**）                         | 广东省                                       |
| **@postcode**   | 生成随机邮政编码           | **lang**（语言，默认**'zh\_CN'**）                         | 100000                                       |
| **@bankcard**   | 生成随机中国银行卡号       | 无                                                         | 6222021234567890123                          |
| **@color**      | 生成随机颜色值             | **format**（格式，默认**'hex'**）                          | #1A2B3C                                      |
| **@ssn**        | 生成中国社会保障号（模拟） | 无                                                         | 440301197406172985                           |
| **@自定义方法**        | build_in_fun.py内自定义方法,比如调用数据构造 | 自定义                                                         | 自定义                           |

### 参数调用方式

* **简单形式**：**@text(200)** - 直接传入数字，自动映射到 **length** 参数。
* **键值对形式**：**@text(length=200)** - 使用 **key=value** 格式，支持多个参数。

## 示例

### 示例 1：基本调用

```
input_str = "Name: @name, Phone: @phone, Email: @email"
result = generator.parse(input_str)
# 输出示例: Name: 李强, Phone: 13812345678, Email: liqiang@test.com
```

### 示例 2：灵活参数

```
input_str = "Text1: @text(20), Text2: @text(length=30), Date: @date(format='%Y/%m/%d')"
result = generator.parse(input_str)
# 输出示例: Text1: 这是一段随机文本, Text2: 这是一段稍微长一点的随机文本, Date: 2025/03/18
```

### 示例 3：多语言支持

```
input_str = "Name: @name(lang='en'), Address: @address(lang='en')"
result = generator.parse(input_str)
# 输出示例: Name: John Doe, Address: 123 Main St, Springfield
```



