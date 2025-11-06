from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Sum, F, Q
from django.urls import reverse_lazy
from django.views.generic import TemplateView, ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.models import User
from store.models import Product, Category, Order, Address
from .forms import ProductForm, CategoryForm, OrderStatusForm
from django.contrib.auth import logout
from django.shortcuts import redirect, render
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.views import View

class StaffRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_staff

class DashboardView(StaffRequiredMixin, TemplateView):
    template_name = 'pharma_admin/dashboard.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['product_count'] = Product.objects.count()
        ctx['category_count'] = Category.objects.count()
        ctx['order_count'] = Order.objects.count()
        ctx['customer_count'] = User.objects.filter(is_staff=False).count()
        revenue = Order.objects.aggregate(
            total=Sum(F('quantity') * F('product__price'))
        )['total'] or 0
        ctx['revenue'] = revenue
        ctx['recent_orders'] = Order.objects.select_related('user','product').order_by('-id')[:10]
        return ctx

class ProductListView(StaffRequiredMixin, ListView):
    model = Product
    template_name = 'pharma_admin/product_list.html'
    context_object_name = 'products'
    paginate_by = 12

    def get_queryset(self):
        qs = super().get_queryset().select_related('category').order_by('-id')
        q = self.request.GET.get('q')
        if q:
            qs = qs.filter(Q(title__icontains=q) | Q(sku__icontains=q))
        return qs

class ProductCreateView(StaffRequiredMixin, CreateView):
    model = Product
    form_class = ProductForm
    template_name = 'pharma_admin/product_form.html'
    success_url = reverse_lazy('pharma_admin:product_list')

class ProductUpdateView(StaffRequiredMixin, UpdateView):
    model = Product
    form_class = ProductForm
    template_name = 'pharma_admin/product_form.html'
    success_url = reverse_lazy('pharma_admin:product_list')

class ProductDeleteView(StaffRequiredMixin, DeleteView):
    model = Product
    template_name = 'pharma_admin/confirm_delete.html'
    success_url = reverse_lazy('pharma_admin:product_list')

class CategoryListView(StaffRequiredMixin, ListView):
    model = Category
    template_name = 'pharma_admin/category_list.html'
    context_object_name = 'categories'
    paginate_by = 20
    def get_queryset(self):
        return Category.objects.all().order_by('-id')

class CategoryCreateView(StaffRequiredMixin, CreateView):
    model = Category
    form_class = CategoryForm
    template_name = 'pharma_admin/category_form.html'
    success_url = reverse_lazy('pharma_admin:category_list')

class CategoryUpdateView(StaffRequiredMixin, UpdateView):
    model = Category
    form_class = CategoryForm
    template_name = 'pharma_admin/category_form.html'
    success_url = reverse_lazy('pharma_admin:category_list')

class CategoryDeleteView(StaffRequiredMixin, DeleteView):
    model = Category
    template_name = 'pharma_admin/confirm_delete.html'
    success_url = reverse_lazy('pharma_admin:category_list')

class OrderListView(StaffRequiredMixin, ListView):
    model = Order
    template_name = 'pharma_admin/order_list.html'
    context_object_name = 'orders'
    paginate_by = 20

    def get_queryset(self):
        qs = Order.objects.select_related('user', 'product', 'address').order_by('-id')
        status = self.request.GET.get('status')
        if status:
            qs = qs.filter(status=status)
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["statuses"] = [
            "Pending",
            "Out For Delivery",
            "Delivered",
            "Shipped",
            "Confirmed",
            "Cancelled",
        ]
        return context

class OrderDetailView(StaffRequiredMixin, DetailView):
    model = Order
    template_name = 'pharma_admin/order_detail.html'
    context_object_name = 'order'

class OrderStatusUpdateView(StaffRequiredMixin, UpdateView):
    model = Order
    form_class = OrderStatusForm
    template_name = 'pharma_admin/order_status_form.html'
    success_url = reverse_lazy('pharma_admin:order_list')

class CustomerListView(StaffRequiredMixin, ListView):
    model = User
    template_name = 'pharma_admin/customer_list.html'
    context_object_name = 'customers'
    paginate_by = 20
    def get_queryset(self):
        return User.objects.filter(is_staff=False).order_by('-date_joined')

class CustomerDetailView(StaffRequiredMixin, DetailView):
    model = User
    template_name = 'pharma_admin/customer_detail.html'
    context_object_name = 'customer'
    
class LogoutConfirmView(StaffRequiredMixin, View):
    template_name = "pharma_admin/logout_confirm.html"

    def get(self, request, *args, **kwargs):
        # just render the confirmation page
        return render(request, self.template_name)

    def post(self, request, *args, **kwargs):
        # log out the user
        logout(request)
        return redirect("login")  # <-- replace with the URL name of your login page