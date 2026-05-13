from rest_framework.throttling import UserRateThrottle


class ReviewDetailThrottel(UserRateThrottle):
    scope='review_detail_throttel'

class ReviewListThrottel(UserRateThrottle):
    scope='review_list_throttel'