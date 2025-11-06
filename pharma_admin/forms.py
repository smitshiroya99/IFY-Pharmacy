from django import forms
from store.models import Product, Category, Order

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['title','slug','sku','short_description','detail_description','product_image','price','category']

class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['title','image','is_active','is_featured'] if hasattr(Category, 'image') else ['title']

class OrderStatusForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['status']