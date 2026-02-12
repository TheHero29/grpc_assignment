import grpc
import banking_pb2
import banking_pb2_grpc

def main():
    # Channels to services
    account_channel = grpc.insecure_channel('localhost:50051')
    transaction_channel = grpc.insecure_channel('localhost:50052')
    account_stub = banking_pb2_grpc.AccountManagementStub(account_channel)
    transaction_stub = banking_pb2_grpc.TransactionServiceStub(transaction_channel)

    # Test 1: Get Balance
    try:
        resp = account_stub.GetBalance(banking_pb2.GetBalanceRequest(user_id="user1"))
        print(f"Balance: {resp.balance}, Status: {resp.status}")
    except grpc.RpcError as e:
        print(f"Error: {e.code()}: {e.details()}")

    # Test 2: Initiate Transfer
    try:
        resp = transaction_stub.InitiateTransfer(banking_pb2.InitiateTransferRequest(
            from_user_id="user1", to_user_id="user2", amount=100.0))
        print(f"Transfer ID: {resp.transaction_id}, Status: {resp.status}")
    except grpc.RpcError as e:
        print(f"Error: {e.code()}: {e.details()}")

    # Test 3: Update Balance (direct)
    try:
        resp = account_stub.UpdateBalance(banking_pb2.UpdateBalanceRequest(user_id="user1", amount=50.0))
        print(f"New Balance: {resp.new_balance}, Status: {resp.status}")
    except grpc.RpcError as e:
        print(f"Error: {e.code()}: {e.details()}")

    # Test 4: Get History
    try:
        resp = transaction_stub.GetTransactionHistory(banking_pb2.GetTransactionHistoryRequest(user_id="user1", limit=5))
        print("History:")
        for tx in resp.transactions:
            print(f"  ID: {tx.transaction_id}, From: {tx.from_user_id}, To: {tx.to_user_id}, Amount: {tx.amount}, Time: {tx.timestamp}")
    except grpc.RpcError as e:
        print(f"Error: {e.code()}: {e.details()}")

    # Cleanup
    account_channel.close()
    transaction_channel.close()

if __name__ == '__main__':
    main()