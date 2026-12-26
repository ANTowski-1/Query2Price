import sqlite3
import yaml
import argparse
import json
import csv
import requests



def getData(prod, debug=False):
    products = list(prod)
    extData = True
    global debugMode
    if debug == False:
        debugMode = False
    else:
        debugMode = True
    getAllegroPrice(prod, len(prod))


def APIConfig(key):
    global apiHeaders
    apiHeaders = {
        #"User-Agent": apiAgent,
        "content-type": "application/json",
        "x-api-key": key,
    }


def getAllegroPrice(products, prodAmount):

    prodNum = 0
    prices = list([''] * 200)

    if debugMode == True:
        print(prodAmount)
        print(products)
        print(products[0])
        print(products[1])

    while prodNum < prodAmount:
        if prodAmount == 1:
            response = requests.post("https://api.reefapi.com/allegro/v1/search", headers = apiHeaders, json={"query": ("\"" + products + "\"")})
        else:
            try:
                response = requests.post("https://api.reefapi.com/allegro/v1/search", headers = apiHeaders, json={"query": ("\"" + products[prodNum]["prod"] + "\"")})
            except:
                try:
                    response = requests.post("https://api.reefapi.com/allegro/v1/search", headers = apiHeaders, json={"query": ("\"" + products[prodNum]["product"] + "\"")})
                except:
                    try:
                        response = requests.post("https://api.reefapi.com/allegro/v1/search", headers = apiHeaders, json={"query": ("\"" + products[prodNum] + "\"")})
                    except:
                        print(response)
                        print("Invalid CSV data!")
                        exit()
        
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
                    if debugMode == True: print("Product number on page: " + str(i))
                    try:
                        if debugMode == True: print(str(response.json()['data']['offers'][i]['price']['amount']))
                        prices[i] = response.json()['data']['offers'][i]['price']['amount']
                        avgPrice = avgPrice + prices[i]
                        if lowPrice > prices[i] or i == 0:
                            lowPrice = prices[i]
                    except:
                        if debugMode == True: print("No price!")
                    i = i + 1
                avgPrice = avgPrice/i
                if prodAmount != 1:
                    print("Product " + str(prodNum) + ":")
                if args.dict == True:
                    priceDict = {'avragePrice': str(avgPrice), 'lowestPrice': str(lowPrice)}
                    print(priceDict)
                else:
                    print("Avrage price: " + str(avgPrice))
                    print("Lowest Price: " + str(lowPrice))
                if extData == True:
                    priceDict = {'avragePrice': str(avgPrice), 'lowestPrice': str(lowPrice)}
                    return(priceDict)
            except:
                print("No offers")
                if debugMode == True:
                    print(response.json())
        else:
            print("API exited with code: " + str(response.status_code))
        prodNum = prodNum + 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Get Allegro prices based on a search query (product name)")
    parser.add_argument('-c', '--config', help='Select path to your YAML configuration file.', default="config.yml", type=str)
    parser.add_argument('-d', '--DB', help='Select path to the result DB. If not set prints the result in CMD', default="cmd", type=str)
    parser.add_argument('--debug', help='Enable debuging mode.', action='store_true')
    parser.add_argument('-p', '--product', help='Add product name, only one at a time. For multiple use the csv file option', type=str)
    parser.add_argument('-m', '--csv', '--multiple', help='Uses data from "prod"/"product" collumn from .CSV file. Can be used for multiple products.', type=str)
    parser.add_argument('--dict', help='Return CMD value as python dictionary', action='store_true')
    args = parser.parse_args()

    try:
        config = yaml.safe_load(open(args.config))
    except yaml.YAMLError as exc:
        print("Config Error: " + exc)




    apiKey = str(config.get('apiKey'))
    debugMode = args.debug

    if args.product is None and args.csv is None:
        print("Include product name(s)!")
        exit()

    if debugMode == True:
        print("Api Key: " + apiKey)
        print("Output: " + args.DB)
        

    if args.DB != 'cmd':
        db = sqlite3.connect(args.DB)
        dbCoursor = sqlite3.coursor()
        if debugMode == True:
            print("Succesfully connected to DB")

    if args.csv is not None:
        with open(args.csv, newline="", encoding='utf-8') as file:
            products = list(csv.DictReader(file))
        prodAmount = len(products)
    else:
        prodAmount = 1
        products = (args.product)

    APIConfig(apiKey)
    getAllegroPrice(products, prodAmount)



