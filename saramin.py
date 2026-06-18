import requests as rq
from bs4 import BeautifulSoup as bs4

# 웹브라우저 통신
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options

# 시간, 판다스
import time
import pandas as pd
from tqdm import tqdm
import re
from html import unescape # html 형식의 깨진 글자들 복원

def clean_text(text):
    # text를 넣어서 clean_text를 실행했는데, text가 None이라면?
    if not text:
        return " "
    
    # text가 있다면(빈 값이 아니라면) 정제
    text = unescape(text)

    # re(정규표현식) : 텍스트를 특정한 패느능터느로 찾아서, 변형
    # re.sub(패턴, 바꿀 문자, 문장) -> 문장에서 '패턴'을 찾아서 '바꿀문자'로 변형
    text = re.sub(r'\s+', ' ', text) # \s : 공백, + : 한칸이상, \s+ : 한 칸 이상의 모든 공백
    return text.strip()
        
def crawling_data(search_word):
    # 1. '주소'를 정함(가져올 정보가 있는 인터넷 주소)
    # 2. requests.get(주소) -> '주소' 에 있는 html을 받아옴
    # **** html => 인터넷에서 정보를 표현하는 파일 형식
    # 3. bs4 => 받아온 html을 '파싱(parsing)', 필요정보 추출
    # 4. bs4.select(구분자)
    # 5. bs4.select_one(구분자)
    # 6. 얻어낸 정보 -> re(정규표현식)으로 '정제' or pandas로 정리 저장


    # keyword = input('검색어를 입력하세요 : ')

    # base_url = f'https://www.saramin.co.kr/zf_user/search?searchType=search&searchword={keyword}'
    # '헤더' -> 브라우저가 서버에 무언가 요청할때
    base_url = f'https://www.saramin.co.kr/zf_user/search'

    headers = {
        # 요청하는 브라우저의 종료
        "user-agent" : 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/149.0.0.0 Safari/537.36',
        # 요청하는 언어의 종류
        "Accept-Language" : 'ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7',
        # "Referer" : base_url,
    }

    # 리퀘스트를 보냄
    # headers : 웹페이지에 정보를 요청하는 브라우저에 대한 내용
    # params : 웹페이지에 이런 정보를 요청(ex. 검색어, 검색 조건)
    # timeout : 웹페이지로부터 회신이 올 때까지 기다리는 시간 최대치
    res = rq.get(base_url, headers=headers, params={'searchword' : search_word}, timeout=10)

    # 만약 response가 <200> 이라면 -> 정상
    # 400에러(서버 에러, 웹페이지) / 500 에러(클라이언트 에러)
    # bs4에게 html을 파싱하도록 객체 생성 BeautifulSoup(html, 파서)
    soup = bs4(res.text, 'html.parser') 
    # print(res.text)

    rows = []

    # find : 전통적인 선택 방식
    # select : 현대적인 선택 방식
    # soup.select(구분자) : '구분자'가 들어가는 모든 내용을 select(선택)
    # soup.find_all('div', class_='item_recruit')
    items = soup.select('div.item_recruit')
    for item in items:
        # 검색 결과 선별
        # 1. 회사명
        # select_one(구분자) : 구분자 이름을 갖는 딱 하나만 가져옴.
        corp_name = item.select_one('strong.corp_name').text

        # 2. 채용 정보
        job_area = item.select_one('div.area_job')

        # 3. 공고 제목
        # <div>로 시작하지 않음. .job_tit 사용 / div가 아니어도 괜찮다.
        # job_tit를 찾아서 one 한개만 가져옴.
        job_title = job_area.select_one('.job_tit').text

        # 4. 조건
        # <div class="job_condition">
        conditions = item.select_one('div.job_condition')
        location = '' # 초기화(깨끗한 값으로 먼저 덮어씌우고 시작)
        condition1 = ''

        if conditions:
            span = conditions.select('span')

            if len(span) > 0:
                # 첫번째 조건은 무조건 위치이다.
                location = span[0].get_text(strip=True)
            
            if len(span) > 1:
                condition1 = span[1].get_text(strip=True)

        # 5. 직무 분야
        job_sector = job_area.select_one('.job_sector')
        job_sector = (job_sector.get_text(strip=True) if job_sector else '')

        # 내가 모은 정보를 '정제' 함
        # print(type(job_title), type(location),type(condition1),type(job_sector),type(corp_name))
        job_title = clean_text(job_title)
        location = clean_text(location)
        condition1 = clean_text(condition1)
        job_sector = clean_text(job_sector)
        corp_name = clean_text(corp_name)

        # rows 리스트, 리스트 안에 딕셔너리 -> 판다스로 만들기 위해
        rows.append({
            '공고 이름' : job_title,
            '회사 위치' : location,
            '조건 1' : condition1,
            '조건 2' : job_sector,
            '회사 이름' : corp_name
        })

    # 최종적으로 얻어진 rows를 pd.DataFrame으로 감싸서 df로 저장.
    df = pd.DataFrame(rows)
    return df

# 진입점(이 파이썬 파일의 '실제 실행되는 부분')
if __name__ == '__main__':
    search_word = input('검색어를 입력해주세요 : ')
    df = crawling_data(search_word)
    print(df)