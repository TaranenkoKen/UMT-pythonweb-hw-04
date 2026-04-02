import asyncio
import argparse
import logging
import shutil
from aiopath import AsyncPath

logging.basicConfig(
    level=logging.ERROR,
    format='%(asctime)s - %(levelname)s - %(message)s'
)


async def copy_file(file_path: AsyncPath, output_folder: AsyncPath):
    try:
        extension = file_path.suffix[1:].lower() if file_path.suffix else "no_extension"
    
        target_dir = output_folder / extension
   
        await target_dir.mkdir(parents=True, exist_ok=True)
       
        target_path = target_dir / file_path.name
        
        loop = asyncio.get_running_loop()
        await loop.run_in_executor(None, shutil.copy2, file_path, target_path)
        
    except Exception as e:
        logging.error(f"Error copying file {file_path}: {e}")


async def read_folder(source_folder: AsyncPath, output_folder: AsyncPath):
    try:
        tasks = []
        async for item in source_folder.iterdir():
            if await item.is_dir():
                tasks.append(read_folder(item, output_folder))
            elif await item.is_file():
                tasks.append(copy_file(item, output_folder))
        
        if tasks:
            await asyncio.gather(*tasks)
            
    except Exception as e:
        logging.error(f"Error reading folder {source_folder}: {e}")


async def main():
    parser = argparse.ArgumentParser(description="Asynchronous sorting of files by extension.")
    parser.add_argument("--source", "-s", required=True, help="Path to the source folder")
    parser.add_argument("--output", "-o", default="dist", help="Destination folder path")
    
    args = parser.parse_args()
    
    source_path = AsyncPath(args.source)
    output_path = AsyncPath(args.output)

    if not await source_path.exists() or not await source_path.is_dir():
        print(f"Error: Source folder '{source_path}' does not exist.")
        return

    print(f"Starting sorting from {source_path} to {output_path}...")
    await read_folder(source_path, output_path)
    print("Done!")


if __name__ == "__main__":
    asyncio.run(main())