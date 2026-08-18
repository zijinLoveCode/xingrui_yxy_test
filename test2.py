import re

def reg_search(text, relist):
    results = []
    for rel in relist:
        data = {}
        for i, j in rel.items():
            match = re.search(j, text)
            if not match:
                data[i] = None
                continue
            # 获取捕获组数据
            groups = match.groups()
            # 针对“换股期限/日期范围”提取并格式化为标准日期列表 ['YYYY-MM-DD', 'YYYY-MM-DD']
            if len(groups) == 6:
                start_date = f"{groups[0]}-{int(groups[1]):02d}-{int(groups[2]):02d}"
                end_date = f"{groups[3]}-{int(groups[4]):02d}-{int(groups[5]):02d}"
                data[i] = [start_date, end_date]
            # 单个捕获组直接取内容
            elif len(groups) == 1:
                data[i] = groups[0]
            # 多个捕获组但不是6个时返回元组或整个匹配串
            elif len(groups) > 1:
                data[i] = list(groups)
            else:
                data[i] = match.group(0)

        results.append(data)

    return results

if __name__ == '__main__':
    text = '''
    标的证券：本期发行的证券为可交换为发行人所持中国长江电力股份有限公司股票（股票代码：600900.SH，股票简称：长江电力）的可交换公司债券。
    换股期限：本期可交换公司债券换股期限自可交换公司债券发行结束日满 12 个月后的第一个交易日起至可交换债券到期日止，即 2023 年 6 月 2日至 2027 年 6 月 1 日止。
    '''
    relist = [{
        # 匹配股票代码
        '标的证券': r'股票代码[：:]\s*([0-9]{6}\.[A-Za-z]+)',
        # 匹配起止年份日期
        '换股期限': r'(\d{4})\s*年\s*(\d{1,2})\s*月\s*(\d{1,2})\s*日\s*至\s*(\d{4})\s*年\s*(\d{1,2})\s*月\s*(\d{1,2})\s*日'
    }]
    res = reg_search(text, relist)
    print(res)