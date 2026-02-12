import grpc
from concurrent import futures
import banking_pb2
import banking_pb2_grpc
from banking_pb2_grpc import AccountManagementServicer

# In-memory storage
accounts = {
    "user1": 1000.0,
    "user2": 500.0
}

class AccountManagementService(AccountManagementServicer):
    def GetBalance(self, request, context):
        user_id = request.user_id
        if user_id not in accounts:
            context.set_code(grpc.StatusCode.NOT_FOUND)
            context.set_details("User not found")
            return banking_pb2.GetBalanceResponse()
        return banking_pb2.GetBalanceResponse(balance=accounts[user_id], status="SUCCESS")

    def UpdateBalance(self, request, context):
        user_id = request.user_id
        amount = request.amount
        if user_id not in accounts:
            context.set_code(grpc.StatusCode.NOT_FOUND)
            context.set_details("User not found")
            return banking_pb2.UpdateBalanceResponse()
        accounts[user_id] += amount
        return banking_pb2.UpdateBalanceResponse(new_balance=accounts[user_id], status="SUCCESS")

def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=4))
    banking_pb2_grpc.add_AccountManagementServicer_to_server(
        AccountManagementService(), server)
    server.add_insecure_port('[::]:50051')
    server.start()
    print("Account server running on port 50051")
    server.wait_for_termination()

if __name__ == '__main__':
    serve()