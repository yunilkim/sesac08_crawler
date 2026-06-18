# 인터넷 요청 -> requests
import requests as rq
# 정적 웹페이지 크롤링 -> bs
from bs4 import BeautifulSoup as bs4
# 동적 웹페이지 크롤링
from selenium import webdriver

# 시간 라이브러리
import time
# 진행률을 표시하는 라이브러리 + for 문
from tqdm import tqdm

# 크롤링한 내용을 엑셀 파일로 저장하기 위해서.
# xlsx -> openpyxl(파이썬으로 엑셀 컨트롤)
# csv -> pandas 를 사용
import pandas as pd
import sys

# requests 라이브러리를 사용해서 웹 페이지를 읽어와라(get)
while True:
    max_page = input('몇 페이지까지 크롤링할까요? \n')
    if max_page.isnumeric() == False:
        print('숫자만 입력하세요.')
    else:
        break

print(f'max_page : {max_page}')

all_corpus = [] # 1, 2, 3, .... max_pages 까지의 크롤링 내역을 한꺼번에 저장 list

for page in tqdm(range(1, int(max_page)+1), desc='크롤링 진행중....'):
    # number = 3
    url = f'https://www.cheongwon.go.kr/portal/petition/open/view?pageIndex={page}'
    response = rq.get(url)
    # print(response)

    # 웹페이지를 분해할 bs4 객체 생성
    # 파싱 = 어떤 정보 덩어리에서 원하는 정보를 추출하는 것
    soup = bs4(response.text, 'html.parser')
    # print(response.text)

    # soup라는 파싱 객체가, 'span'이라는 양식의 class를 찾아서
    # class='category'라고 적힌 내용을 category라는 변수 이름에 저장
    category = soup.find_all('span', class_='category')
    subject = soup.find_all('span', class_='subject')
    petition = soup.find_all('span', class_='text')
    # print(category, subject, petition)

    # 크롤링한 결과물을 보기 쉬운 형태로 변환
    corpus = []
    for c, s, t in zip(category, subject, petition):
        corpus.append([c.text, s.text.lstrip().rstrip(), t.text.lstrip().rstrip()])
    
    all_corpus.extend(corpus)

    time.sleep(2) # 2초정도 정지

# corpus : 말뭉치(딥러닝에서 자연어 데이터의 뭉치)
df = pd.DataFrame(all_corpus, columns=['카테고리', '제목', '청원내용'])
# print(df.head())

df.to_csv('./cheongwon_multiple.csv', encoding='utf-8-sig', index=False)
print('저장 완료')