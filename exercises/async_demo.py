import asyncio


async def fetch_city(city):
    print("start", city)
    await asyncio.sleep(2)      # simula esperar 2 segundos a la API
    print("end", city)


#async def main():
#    await fetch_city("New York")
#    await fetch_city("Los Angeles") 
    
async def main():
    await asyncio.gather(           # arranca las tres juntas
        fetch_city("Berlin"),
        fetch_city("Leipzig"),
        fetch_city("Chemnitz"),
    )                               # espera a que acaben las tres: 2 segundos
    
asyncio.run(main())