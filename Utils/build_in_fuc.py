from faker import Faker
import re
from datetime import datetime
import random
import string
import ast
from Utils.excel_handler import ExcelHandler

class BuiltInMethods:
    # 初始化 Faker 为中文
    fake = Faker('zh_CN')

    @staticmethod
    def get_name(lang='zh_CN'):
        return Faker(lang).name()

    @staticmethod
    def get_email(domain=None):
        name = BuiltInMethods.fake.user_name()
        domain = domain or 'test.com'
        return f"{name}@{domain}"

    @staticmethod
    def get_phone(country='cn'):
        if country == 'cn':
            prefixes = ['13', '15', '17', '18', '19']
            return random.choice(prefixes) + ''.join(random.choices('0123456789', k=9))
        return Faker(country).phone_number().replace('-', '').replace(' ', '')

    @staticmethod
    def get_address(lang='zh_CN'):
        return Faker(lang).address()

    @staticmethod
    def get_date(format='%Y-%m-%d'):
        return datetime.now().strftime(format)

    @staticmethod
    def get_time(format='%H:%M:%S'):
        return datetime.now().strftime(format)

    @staticmethod
    def get_datetime(format='%Y-%m-%d %H:%M:%S'):
        return datetime.now().strftime(format)

    @staticmethod
    def get_number(min=0, max=100):
        return random.randint(min, max)

    @staticmethod
    def get_text(lang='zh_CN',length=50):
        if lang == 'zh_CN':
            random_text = ''.join(BuiltInMethods.fake.random_choices(elements="我是一条测试数据", length=length))
        else:
            random_text = ''.join(BuiltInMethods.fake.pystr(min_chars=length, max_chars=length))
        return random_text

    @staticmethod
    def get_id():
        return BuiltInMethods.fake.uuid4()

    @staticmethod
    def get_ip():
        return BuiltInMethods.fake.ipv4()

    @staticmethod
    def get_url(protocol='http'):
        return f"{protocol}://{BuiltInMethods.fake.domain_name()}"

    @staticmethod
    def get_company(lang='zh_CN'):
        return Faker(lang).company()

    @staticmethod
    def get_username(length=8):
        return BuiltInMethods.fake.user_name()[:length]

    @staticmethod
    def get_password(length=12):
        chars = string.ascii_letters + string.digits + string.punctuation
        return ''.join(random.choice(chars) for _ in range(length))

    @staticmethod
    def get_idcard():
        areas = ['110101', '310101', '440301', '510101']
        area = random.choice(areas)
        birth = BuiltInMethods.fake.date_of_birth(minimum_age=18, maximum_age=80).strftime('%Y%m%d')
        seq = str(random.randint(0, 999)).zfill(3)
        pre17 = area + birth + seq
        weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
        check = '10X98765432'
        s = sum(int(pre17[i]) * weights[i] for i in range(17)) % 11
        return pre17 + check[s]

    @staticmethod
    def get_landline(area=None):
        areas = ['010', '021', '020', '0755'] if not area else [area]
        area_code = random.choice(areas)
        number = ''.join(random.choices('0123456789', k=8 if area_code != '010' else 7))
        return f"{area_code}-{number}"

    @staticmethod
    def get_job(lang='zh_CN'):
        return Faker(lang).job()

    @staticmethod
    def get_creditcard(type=None):
        return BuiltInMethods.fake.credit_card_number(card_type=type)

    @staticmethod
    def get_city(lang='zh_CN'):
        return Faker(lang).city()

    @staticmethod
    def get_province(lang='zh_CN'):
        return Faker(lang).province() if lang == 'zh_CN' else Faker(lang).state()

    @staticmethod
    def get_postcode(lang='zh_CN'):
        return Faker(lang).postcode()

    @staticmethod
    def get_bankcard():
        prefixes = ['622202', '621483', '622848']
        return random.choice(prefixes) + ''.join(random.choices('0123456789', k=13))

    @staticmethod
    def get_color(format='hex'):
        return BuiltInMethods.fake.hex_color() if format == 'hex' else BuiltInMethods.fake.color_name()

    @staticmethod
    def get_ssn():
        return BuiltInMethods.get_idcard()  # 默认使用身份证号模拟中国社会保障号

    @staticmethod
    def create_sn_details():
        excel_handler =  ExcelHandler('Test/TestFiles/导入收料sn模版.xlsx')
        excel_handler.load_excel()
        random_sn = excel_handler.generate_random_sn()
        excel_handler.replace_cells_with_values(fixed_cols=["物料编码"], target_cells=[(2, 1)], data_values=[random_sn])
        return 'Test/TestFiles/导入收料sn模版.xlsx'

class TestDataGenerator:
    def __init__(self):
        self.methods = {
            'name': BuiltInMethods.get_name,
            'email': BuiltInMethods.get_email,
            'phone': BuiltInMethods.get_phone,
            'address': BuiltInMethods.get_address,
            'date': BuiltInMethods.get_date,
            'time': BuiltInMethods.get_time,
            'datetime': BuiltInMethods.get_datetime,
            'number': BuiltInMethods.get_number,
            'text': BuiltInMethods.get_text,
            'id': BuiltInMethods.get_id,
            'ip': BuiltInMethods.get_ip,
            'url': BuiltInMethods.get_url,
            'company': BuiltInMethods.get_company,
            'username': BuiltInMethods.get_username,
            'password': BuiltInMethods.get_password,
            'idcard': BuiltInMethods.get_idcard,
            'landline': BuiltInMethods.get_landline,
            'job': BuiltInMethods.get_job,
            'creditcard': BuiltInMethods.get_creditcard,
            'city': BuiltInMethods.get_city,
            'province': BuiltInMethods.get_province,
            'postcode': BuiltInMethods.get_postcode,
            'bankcard': BuiltInMethods.get_bankcard,
            'color': BuiltInMethods.get_color,
            'ssn': BuiltInMethods.get_ssn,
            'snfile': BuiltInMethods.create_sn_details
        }
        self.pattern = re.compile(r'@(\w+)(?:\((.*?)\))?')

    def parse(self, input_str):
        def replace_match(match):
            tag, params_str = match.groups()
            method = self.methods.get(tag)
            if method:
                params = self._parse_params(params_str or '')
                return str(method(**params))
            return match.group(0)
        return self.pattern.sub(replace_match, input_str)

    def _parse_params(self, params_str):
        params = {}
        if not params_str:
            return params
        # 支持 @text(200) 形式
        if params_str.isdigit():
            return {'length': int(params_str)}
        # 支持 @text(length=200) 形式
        for param in params_str.split(','):
            key, value = param.split('=')
            try:
                params[key.strip()] = ast.literal_eval(value.strip())
            except:
                params[key.strip()] = value.strip()
        return params

# 使用示例
if __name__ == "__main__":
    generator = TestDataGenerator()
    test_str = (
        "Name: @name, Text1: @text(20), Text2: @text(length=30), Text3: @text(lang=en,length=30)"
        "SSN: @ssn, Phone: @phone, IDCard: @idcard"
    )
    result = generator.parse(test_str)
    print(result)
