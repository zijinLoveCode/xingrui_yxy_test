import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

def saveCSV(data,filename):
    if data: #爬取到数据
        df = pd.DataFrame(data)
        df.drop_duplicates(subset=["Bond Code", "ISIN"], inplace=True)

        columns_order = ["ISIN", "Bond Code", "Issuer", "Bond Type", "Issue Date", "Latest Rating"]
        df = df.reindex(columns=columns_order)

        df.to_csv(filename, index=False, encoding="utf-8")

        print(f"爬取成功！共保存{len(df)}条记录至:{filename}")
        print("前5条数据预览：")
        print(df.head())
    else:
        print("未找到有效数据")

def getDatas(url,BondTypeData,year,filename):
    #设置selenium的参数
    options = webdriver.ChromeOptions()
    options.add_argument('--disable-gpu')
    options.add_argument('--no-sandbox')
    options.add_argument('--window-size=1920,1080')

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    wait = WebDriverWait(driver, 15) #等待页面元素渲染

    try:
        driver.get(url)
        print("selenium正在接管浏览器")
        # 模拟填充筛选条件 Bond Type=Treasury Bond, Issue Year=2023
        BondType = wait.until(EC.presence_of_element_located((By.XPATH, '//*[@id="Bond_Type_select"]')))
        Select(BondType).select_by_visible_text(f"{BondTypeData}") # Bond Type选择器文本匹配
        IssueYear = wait.until(EC.presence_of_element_located((By.XPATH,'//*[@id="Issue_Year_select"]')))
        Select(IssueYear).select_by_visible_text(f"{year}") # 年份选择器文本匹配
        SearchBtn = wait.until(EC.presence_of_element_located((By.XPATH,'//*[@id="resetValue"]/div/div[7]/a[1]'))) # 定位搜索按钮
        SearchBtn.click()
        print(f"Bond Type为：{BondTypeData}，年份为：{year},已提交，正在搜索...")
        time.sleep(3) #等待搜索结果
        datas = []
        current_page = 1

        while True:
            wait.until(EC.presence_of_element_located((By.XPATH,'//table//tbody/tr'))) #等待表格加载
            rows = driver.find_elements(By.XPATH,'//table//tbody/tr')
            print(f"在第{current_page}页，找到了{len(rows)}条数据，即将处理...")
            for row in rows:
                col_selenium = row.find_elements(By.TAG_NAME, "td") #拿到本行的每一列元素对象
                if len(col_selenium) == 0:
                    continue
                col_data = []
                for col in col_selenium: #对元素对象进行提取
                    col_data.append((col.get_attribute("innerText") or col.get_attribute("textContent") or col.text).strip())
                if len(col_data) >= 4 and any(col_data):
                    isin = col_data[0] if len(col_data) > 0 else "未找到"

                    #准备数据
                    use_data = {
                        "ISIN": isin,
                        "Bond Code": col_data[1] if len(col_data) > 1 else "未给出",
                        "Issuer": col_data[2] if len(col_data) > 2 else "未给出",
                        "Bond Type": col_data[3] if len(col_data) > 3 else f"{BondTypeData}",
                        "Issue Date": col_data[4] if len(col_data) > 4 else f"{year}",
                        "Latest Rating": col_data[5] if len(col_data) > 5 else "未给出"
                    }
                    datas.append(use_data)

            #下一页
            NextBtn = driver.find_elements(
                By.XPATH, "//li[contains(@class, 'page-next') and not(contains(@class, 'disabled'))]/a"
            )

            if not NextBtn:
                print("已经是最后一页。爬虫结束！")
                break

            # 点击下一页并等待渲染
            driver.execute_script("arguments[0].click();", NextBtn[0])
            current_page += 1
            time.sleep(2)
        #保存数据
        saveCSV(data=datas,filename=filename)

    except:
        pass

if __name__ == '__main__':
    url = 'https://www.chinamoney.com.cn/english/bdInfo/'
    getDatas(url,'Treasury Bond','2023','tes1.csv')