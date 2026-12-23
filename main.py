import sqlite3
import yaml
import argparse
import json
import csv
import requests

parser = argparse.ArgumentParser(description="Get Allegro prices based on a search query (product name)")
parser.add_argument('-c', '--config', help='Select path to your YAML configuration file.', default="config.yml", type=str)
parser.add_argument('-d', '--DB', help='Select path to the result DB. If not set prints the result in CMD', default="cmd", type=str)
parser.add_argument('--debug', help='Enable debuging mode.', action='store_true')
parser.add_argument('-p', '--product', help='Add product name, only one at a time. For multiple use the csv file option', type=str)
parser.add_argument('-m', '--csv', '--multiple', help='Allows you to include the queried products as .CSV file', type=str)
parser.add_argument('--dict', help='Return CMD value as python dictionary', action='store_true')
args = parser.parse_args()

try:
    config = yaml.safe_load(open(args.config))
except yaml.YAMLError as exc:
    print("Config Error: " + exc)

apiKey = str(config.get('apiKey'))

if args.product is None and args.csv is None:
    print("Include product name(s)!")
    exit()

if args.debug == True:
    print("Api Key: " + apiKey)
    print("Output: " + args.DB)
    

if args.DB != 'cmd':
    db = sqlite3.connect(args.DB)
    dbCoursor = sqlite3.coursor()
    if args.debug == True:
        print("Succesfully connected to DB")

apiHeaders = {
    #"User-Agent": apiAgent,
    "content-type": "application/json",
    "x-api-key": apiKey,

}

prodNum = 0
prodAmount = 0

if args.csv == "":
    with open(args.csv, newline="", encoding='utf-8') as file:
        products = list(csv.DictReader(file))
    prodAmount = len(products)
else:
    prodAmount = 1
    products = (args.product)

prices = list([''] * 200)


if args.debug == True:
    print(prodAmount)
while prodNum < prodAmount:
    if prodAmount == 1:
        response = requests.post("https://api.reefapi.com/allegro/v1/search", headers = apiHeaders, json={"query": ("\"" + products + "\"")})
    else:
        response = requests.post("https://api.reefapi.com/allegro/v1/search", headers = apiHeaders, json={"query": ("\"" + products[prodNum] + "\"")})

    if response.status_code == 200:
        # for p in response.json()["data"]:
        #     # if p < 2:
        #     prices[0] = "d"
        #     prices[p] = response.json()["data"][p]
        #     print(prices[p])
        # resJson = list(response.json()["data"])
        i = 0
        lowPrice = 0
        avgPrice = 0
        try:
            while i < len(response.json()['data']['offers']):
                if args.debug == True: print("Product number on page: " + str(i))
                try:
                    if args.debug == True: print(str(response.json()['data']['offers'][i]['price']['amount']))
                    prices[i] = response.json()['data']['offers'][i]['price']['amount']
                    avgPrice = avgPrice + prices[i]
                    if lowPrice > prices[i] or i == 0:
                        lowPrice = prices[i]
                except:
                    if args.debug == True: print("No price!")
                i = i + 1
            avgPrice = avgPrice/i
            if args.dict == True:
                priceDict = {'avragePrice': str(avgPrice), 'lowestPrice': str(lowPrice)}
                print(priceDict)
            else:
                print("Avrage price: " + str(avgPrice))
                print("Lowest Price: " + str(lowPrice))
        except:
                print("No offers")
                if args.debug == True:
                    print(response.json())
    else:
        print("API exited with code: " + str(response.status_code))
    prodNum = prodNum + 1
