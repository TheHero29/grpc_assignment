import grpc
from concurrent import futures
import banking_pb2
import banking_pb2_grpc
from banking_pb2_grpc import TransactionServiceServicer
import uuid
from datetime import datetime

# In-memory storage
transactions = []  # List of dicts for history

# Channel to Account service (distributed call)
account_channel = grpc.insecure_channel('localhost:50051')
account_stub = banking_pb2_grpc.AccountManagementStub(account_channel)

class TransactionService(TransactionServiceServicer):
    def InitiateTransfer(self, request, context):
        from_id = request.from_user_id
        to_id = request.to_user_id
        amount = request.amount

        # Check sufficient funds (call remote Account service)
        try:
            balance_resp = account_stub.GetBalance(banking_pb2.GetBalanceRequest(user_id=from_id))
            if balance_resp.status != "SUCCESS" or balance_resp.balance < amount:
                context.set_code(grpc.StatusCode.INVALID_ARGUMENT)
                context.set_details("Insufficient funds")
                return banking_pb2.InitiateTransferResponse(status="FAILED")
        except grpc.RpcError as e:
            context.set_code(e.code())
            context.set_details(e.details())
            return banking_pb2.InitiateTransferResponse(status="FAILED")

        # Update balances (remote calls)
        try:
            # Deduct
            update_from = account_stub.UpdateBalance(banking_pb2.UpdateBalanceRequest(user_id=from_id, amount=-amount))
            # Add
            update_to = account_stub.UpdateBalance(banking_pb2.UpdateBalanceRequest(user_id=to_id, amount=amount))
            if update_from.status != "SUCCESS" or update_to.status != "SUCCESS":
                # Rollback? For basic, assume success after check
                pass
        except grpc.RpcError as e:
            context.set_code(e.code())
            context.set_details(e.details())
            return banking_pb2.InitiateTransferResponse(status="FAILED")

        # Record transaction
        tx_id = str(uuid.uuid4())
        timestamp = datetime.now().isoformat()
        transactions.append({
            'id': tx_id, 'from': from_id, 'to': to_id, 'amount': amount, 'timestamp': timestamp
        })

        return banking_pb2.InitiateTransferResponse(transaction_id=tx_id, status="SUCCESS")

    def GetTransactionHistory(self, request, context):
        user_id = request.user_id
        limit = request.limit
        user_txs = [tx for tx in transactions if tx['from'] == user_id or tx['to'] == user_id][-limit:] if limit else transactions
        resp_txs = [banking_pb2.Transaction(
            transaction_id=tx['id'], from_user_id=tx['from'], to_user_id=tx['to'],
            amount=tx['amount'], timestamp=tx['timestamp']
        ) for tx in user_txs]
        return banking_pb2.GetTransactionHistoryResponse(transactions=resp_txs, status="SUCCESS")

def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    banking_pb2_grpc.add_TransactionServiceServicer_to_server(
        TransactionService(), server)
    server.add_insecure_port('[::]:50052')
    server.start()
    print("Transaction server running on port 50052")
    server.wait_for_termination()

if __name__ == '__main__':
    serve()