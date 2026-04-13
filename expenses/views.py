from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters
from rest_framework import viewsets, permissions, generics
from rest_framework.response import Response

from .models import Expense, Category
from .permissions import IsOwnerOrAdmin
from .serializers import ExpenseSerializer, CategorySerializer, UserSerializer
from django.contrib.auth.models import User
from rest_framework.decorators import action
from django.db.models import Sum

# Create your views here.
class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_class = [permissions.AllowAny]


class ExpenseViewSet(viewsets.ModelViewSet):
    queryset = Expense.objects.select_related('category', 'user').all()
    serializer_class = ExpenseSerializer
    permissions_class = [IsOwnerOrAdmin]

    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'date']
    search_fields = ['description']
    ordering_fields = ['date', 'amount']

    def get_queryset(self):
        return self.queryset.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=False, methods=['get'])
    def summary(self, request):
        # get current logged user's query'
        user_expenses = self.get_queryset()

         # get total sum
        total_expense = user_expenses.aggregate(Sum('amount'))['amount__sum'] or 0

        # get monthly expense sum
        from django.utils import timezone
        current_month = timezone.now().month
        monthly_expense = user_expenses.filter(date__month=current_month).aggregate(Sum('amount'))['amount__sum'] or 0

        return Response({
            'total_expense': total_expense,
            'monthly_expense': monthly_expense,
            'currency': 'LKR'
        })

class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.AllowAny]
