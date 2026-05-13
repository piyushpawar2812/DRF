from rest_framework.pagination import PageNumberPagination,LimitOffsetPagination,CursorPagination


class ReviewListPagination(PageNumberPagination):
    page_size=3  # A numeric value indicating the page size
    page_query_param='pa' # A string value indicating the name of the query parameter
    page_size_query_param='size'
    max_page_size=1

class ReviewListLimitOffset(LimitOffsetPagination):
    default_limit=3
    max_limit=3
    offset_query_param='start'
    limit_query_param='limitss'

class ReviewCursorPagination(CursorPagination):
    page_size=3
    ordering='-ratings'