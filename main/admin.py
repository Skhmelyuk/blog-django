from django.contrib import admin
from django.utils.html import format_html
from .models import Post, Category

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
  list_display = ("id", "name", "slug" )
  prepopulated_fields = {"slug" : ("name", )}
  

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
  list_display = ( "id", "title", "author", "image_tag", "created_at", "updated_at" )
  prepopulated_fields = {"slug" : ("title", )}
  list_editable = ("title", "author")
  list_filter = ("created_at", "updated_at", "category")
  search_fields = ("title", "content" )
  ordering = ("-created_at", )

  def image_tag(self, odj):
    if odj.image:
      return format_html(
        '<img src="{}" style="width: 50px; height: 50px; object-fit: cover; border-radius: 4px" />',
         odj.image.url,
      )
    return format_html('<span>не має зображення</span>')
  
  image_tag.short_description = "Image"
