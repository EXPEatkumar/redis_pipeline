import redis
import time

def delete_keys_by_prefix(redis_client, prefix, bacth_size=100):
    """
    Kept the batch small to avoid blocking redis for long time and for local
    testing purpose. In production, it can be increased to few thousands.
    """
    cursor = 0
    total_deleted = 0
    while True:
        cursor, keys = redis_client.scan(cursor=cursor, match=f"{prefix}*", count=bacth_size)
        if keys:
            redis_client.delete(*keys)
            total_deleted += len(keys)
        if cursor == 0:
            break
    print("Total keys deleted:", total_deleted)

def run_pipeline_example():
    # 1. connect to the redis host
    redis_client = redis.Redis(host='localhost', port=6379, decode_responses=True)

    # 2. Wihtout pipeline inserts
    start = time.time()
    for i in range(1, 10001):
        redis_client.set(f'poc_key{i}', f'value{i}')    
    end = time.time()

    print(f"Time taken without pipeline: {end - start:.4f} seconds")

    # 3. Pipeline inserts
    pipeline = redis_client.pipeline()
    start = time.time()
    for i in range(1, 10001):
        pipeline.set(f'poc_key_pipeline{i}', f'value{i}')
    pipeline.execute()
    print(f"Time taken with pipeline: {time.time() - start:.4f} seconds")

    # 4. Fetch and print a sample key to verify
    values = redis_client.mget(['poc_key1', 'poc_key_pipeline1'])
    print(f"Sample values fetched: {values}")

    # 5. Cleanup
    delete_keys_by_prefix(redis_client, 'poc_key')

    print("cleanup done.")

    

if __name__ == "__main__":
    run_pipeline_example()
