from django.contrib import admin
from django.urls import path, re_path
from django.contrib.auth import views as auth_views
from django.conf import settings
from django.views.static import serve

from users import views as user_views
from shorts import views as short_views
from forum import views as forum_views
from chat import views as chat_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('signup/', user_views.signup_view, name='signup'),
    path('login/', auth_views.LoginView.as_view(template_name='users/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),

    # Longs & Shorts Video Routes
    path('', short_views.longs_feed, name='shorts_feed'),
    path('shorts/', short_views.shorts_reel, name='shorts_reel'),
    path('watch/<uuid:short_id>/', short_views.video_detail, name='video_detail'),
    path('shorts/add/', short_views.create_short, name='create_short'),
    path('shorts/<uuid:short_id>/like/', short_views.toggle_like, name='toggle_like'),
    path('shorts/<uuid:short_id>/save/', short_views.toggle_save, name='toggle_save'),
    path('shorts/<uuid:short_id>/share/', short_views.add_share, name='add_share'),
    path('shorts/<uuid:short_id>/comment/', short_views.comment_short, name='comment_short'),

    # Quora Forum & Spaces Routes
    path('forum/', forum_views.forum_list, name='forum_list'),
    path('forum/add/', forum_views.create_thread, name='create_thread'),
    path('forum/space/add/', forum_views.create_space, name='create_space'),
    path('forum/vote/<str:item_type>/<str:item_id>/<str:action>/', forum_views.vote_item, name='vote_item'),
    path('forum/<uuid:thread_id>/', forum_views.thread_detail, name='thread_detail'),

    # Chat & Profile Routes
    path('chat/group/create/', chat_views.create_group, name='create_group'),
    path('chat/dm/<str:username>/', chat_views.start_dm, name='start_dm'),
    path('chat/<str:room_name>/fetch/', chat_views.fetch_messages, name='fetch_messages'),
    path('chat/<str:room_name>/', chat_views.chat_room, name='chat_room'),
    path('user/edit/save/', user_views.edit_profile, name='edit_profile'),
    path('user/<str:username>/', user_views.profile_view, name='profile'),
    path('user/<str:username>/follow/', user_views.toggle_follow, name='toggle_follow'),
]