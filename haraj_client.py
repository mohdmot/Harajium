"""
==============================================================================
Haraj API Client
==============================================================================
A standalone, comprehensive client for interacting with the Haraj GraphQL API.
Manages Haraj API requests and automatic token lifecycle management.

------------------------------------------------------------------------------
Function Usage Guide:
------------------------------------------------------------------------------

1. Initialization:
   client = Haraj()

2. Login with Credentials:
   tokens = client.login(phone_or_username="05XXXXXXXX", password="your_password")
   - Returns authentication data and tokens: accessToken, refreshToken, username, status.

3. Login with Token (Direct login without password):
   res = client.login_with_token(refresh_token="eyJ...")
   # Or:
   res = client.login_with_token(token="eyJ...")
   - Authenticates immediately using a stored token and fetches user data without requiring a password.

4. Get Current Tokens:
   current_tokens = client.get_tokens()
   - Returns a dictionary containing: {access_token, refresh_token, username, at_valid_until, ...}

5. Check Phone Registered:
   info = client.check_phone_registered("0503910717")
   - Returns phone number status: status, isMobile, notValidReason.

6. Refresh Access Token Manually:
   success = client.refresh_access_token()
   - Refreshes accessToken via the stored refreshToken and updates session validity.

7. Search Ads / Listings:
   posts = client.search(
       query="Toyota",
       page=0,
       cities=["البحرين","الإمارات","الكويت","عرعر","الجوف","الرياض","الشرقيه","مكه","جده","ينبع","حفر الباطن","المدينة","الطايف","تبوك","القصيم","حائل","أبها","عسير","الباحة","جيزان","نجران"],  # Optional (don't use a city that not exist in previous list)
       only_with_image=True        # Optional
   )
   - Returns search results and listings list (items) with full metadata.


8. Search Suggestions / Autocomplete:
   keywords = client.search_suggest(initial_chars="طائر")
   - Returns suggested keywords and tags matching the prefix.

9. Similar Posts:
   similar = client.get_similar_posts(post_id=193487317)
   - Returns listings related / similar to a specific post.

10. Get Comments:
    comments = client.get_comments(post_id=193487317, page=1)
    - Returns a list of comments under a post along with commenters' usernames and timestamps.

11. Submit Comment:
    res = client.submit_comment(post_id=193487317, comment="ما شاء الله")
    - Publishes a comment under the post using the authenticated account and returns {status: true}.

12. Get Notifications / Notes:
    notes = client.get_notes(set_read=False)
    - Fetches account notifications, replies, and unread alerts.

13. Logout:
    client.logout()
    - Clears stored tokens and resets session state.
==============================================================================
"""

import time
import logging
from typing import Optional, List, Dict, Any
import requests

logger = logging.getLogger("Haraj")


# ==============================================================================
# GraphQL Queries & Mutations
# ==============================================================================

GRAPHQL_FRAGMENTS = """
fragment PostFields on Post {
  id
  title
  postDate
  updateDate
  authorUsername
  authorId
  URL
  bodyTEXT
  bodyHTML
  thumbURL
  hasImage
  hasVideo
  city
  geoCity
  geoNeighborhood
  geoHash
  tags
  imagesList
  imageDescriptions {
    imagePath
    text
  }
  commentEnabled
  commentStatus
  isPromoted
  commentCount
  upRank
  downRank
  status
  postType
  generalInfo {
    key
    value
  }
  price {
    formattedPrice
    inputPrice
  }
  realEstateInfo {
    ...realEstateOptions
  }
  carInfo {
    sellOrWaiver
    is4DW
    model
    mileage
    fuel
    gear
    condition
    carOrRelated
    Bank
  }
  tagsFilters
  jobsInfo {
    jobs_OfferType
    jobs_ExperienceLevel
    jobs_ContractType
    jobs_Qualification
    jobs_CommercialeRgisterNumber
  }
  postNotesList {
    iconName
    iconUrl
    note
    link
  }
  BuyButton {
    Link
    StoreName
    Name
    canRequestWasataService
    isMakeOfferEnabled
  }
  generalInfo {
    key
    value
  }
}

fragment realEstateOptions on reInfo {
  re_REGA_Advertiser_registration_number
  re_REGA_Authorization_number
}
"""

QUERY_IS_SIGNUP_INPUT_REGISTERED = """
query IsSignUpInputRegistered($input: String!) {
  isSignUpInputRegistered(input: $input) {
    status
    isMobile
    notValidReason
  }
}
"""

MUTATION_LOGIN = """
mutation login($username: String!, $password: String!, $oldToken: String!, $loginByURL: String) {
  login(
    username: $username
    password: $password
    oldRefreshToken: $oldToken
    loginByURL: $loginByURL
  ) {
    accessToken
    ATvalidUntil
    refreshToken
    RTvalidUntil
    ul
    username
    message
    status
  }
}
"""

MUTATION_REFRESH_TOKEN = """
mutation RefreshAccessToken($refreshToken: String!) {
  refreshAccessToken(refreshToken: $refreshToken) {
    accessToken
    refreshToken
    ATvalidUntil
    ul
    status
    username
    countMessages
    countNotes
    message
  }
}
"""

QUERY_SEARCH_SUGGEST = """
query searchSuggest($initalChars: String!, $tag: String) {
  searchSuggest(initalChars: $initalChars, tag: $tag) {
    keywords
  }
}
"""

QUERY_SEARCH = f"""
query Search(
  $id: [Int],
  $cities: [String],
  $search: String!,
  $city: String,
  $authorUsername: String,
  $page: Int,
  $limit: Int,
  $afterPostDate: Int,
  $afterUpdateDate: Int,
  $tag: String,
  $tags: [String],
  $carExtraInfo: CarExtraInfo,
  $priceRange: PriceRange,
  $near: String,
  $onlyWithImage: Boolean,
  $onlyWithVideo: Boolean,
  $duringDate: String,
  $userLocation: GeoPoint,
  $notTag: String,
  $hideShowRooms: Boolean,
  $orderByPostId: Boolean
) {{
  search(
    id: $id
    search: $search
    city: $city
    cities: $cities
    authorUsername: $authorUsername
    page: $page
    limit: $limit
    afterPostDate: $afterPostDate
    afterUpdateDate: $afterUpdateDate
    tag: $tag
    tags: $tags
    CarExtraInfo: $carExtraInfo
    priceRange: $priceRange
    near: $near
    onlyWithImage: $onlyWithImage
    onlyWithVideo: $onlyWithVideo
    userLocation: $userLocation
    duringDate: $duringDate
    notTag: $notTag
    hideShowRooms: $hideShowRooms
    orderByPostId: $orderByPostId
  ) {{
    analyticsContext
    items {{
      ...PostFields
    }}
    pageInfo {{
      hasNextPage
    }}
    viewOptions {{
      hasSellersList
    }}
  }}
}}
{GRAPHQL_FRAGMENTS}
"""

QUERY_SIMILAR_POSTS = f"""
query SimilarPosts($id: Int!, $lat: Float, $lon: Float) {{
  similarPosts(id: $id, lat: $lat, lon: $lon) {{
    id
    groupTags {{
      tag
      city
      posts {{
        analyticsContext
        items {{
          ...PostFields
        }}
        pageInfo {{
          hasNextPage
        }}
      }}
    }}
  }}
}}
{GRAPHQL_FRAGMENTS}
"""

QUERY_COMMENTS = """
query Comments(
  $postId: Int!,
  $commentsId: [Int!],
  $page: Int,
  $token: String,
  $newestFirst: Boolean,
  $oldestFirst: Boolean
) {
  comments(
    postId: $postId
    id: $commentsId
    page: $page
    token: $token
    newestFirst: $newestFirst
    oldestFirst: $oldestFirst
  ) {
    items {
      id
      authorUsername
      authorId
      authorLevel
      body
      isNewUser
      status
      deleteReason
      seqId
      date
      isReply
      replyToCommentId
      mention {
        textContainsMention
        username
        handler
        userId
      }
    }
    pageInfo {
      hasNextPage
      hasPreviousPage
    }
  }
}
"""

MUTATION_SUBMIT_COMMENT = """
mutation submitComment($token: String!, $postId: Int!, $comment: String!, $replyToCommentId: Int) {
  submitComment(
    token: $token
    postId: $postId
    comment: $comment
    replyToCommentId: $replyToCommentId
  ) {
    status
    notValidReason
  }
}
"""

QUERY_NOTES = """
query NotesQuery($token: String!, $setRead: Boolean) {
  notes(token: $token, setRead: $setRead) {
    status
    items {
      type
      icon
      related_title
      related_user
      related_ads_num
      pm_list_id
      pay_value
      status
      date
      viewType
      viewTypeValue
      city
      searchKeyword
      tag
      thumbURL
      displayTitle
      displayBody
      url
      isActive
    }
  }
}
"""


# ==============================================================================
# Haraj Client Class
# ==============================================================================

class Haraj:
    """
    Haraj GraphQL Client.
    Uses a persistent HTTP session, JWT authentication, and Haraj API endpoints.
    """

    BASE_GRAPHQL_URL = "https://graphql.haraj.com.sa/"
    DEFAULT_CLIENT_ID = "g712I2lU-SjDM-PlbJ-HtH1-CvEuaKu3zqVjv3"
    DEFAULT_VERSION = "N0.0.1 , 2026-11-18 01/"

    def __init__(
        self,
        client_id: Optional[str] = None,
        version: Optional[str] = None,
        timeout: int = 25,
    ):
        """
        Initialize the Haraj client.

        :param client_id: Haraj client identifier
        :param version: Haraj web client version
        :param timeout: HTTP request timeout in seconds
        """
        self.client_id = client_id or self.DEFAULT_CLIENT_ID
        self.version = version or self.DEFAULT_VERSION
        self.timeout = timeout
        self.session = requests.Session()

        # Auth state
        self.access_token: Optional[str] = None
        self.refresh_token: Optional[str] = None
        self.at_valid_until: int = 0
        self.rt_valid_until: int = 0
        self.username: Optional[str] = None
        self.user_level: Optional[int] = None
        self.phone: Optional[str] = None

        # Base headers
        self.default_headers = {
            "accept": "*/*",
            "accept-language": "en-US,en;q=0.9,ar;q=0.8,ar-SA;q=0.7",
            "content-type": "application/json",
            "priority": "u=1, i",
            "referrer": "https://haraj.com.sa/",
            "trackid": "",
            "user-agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
            ),
        }

    # --------------------------------------------------------------------------
    # Internal Request Helper
    # --------------------------------------------------------------------------

    def _execute_graphql(
        self,
        query_name: str,
        query: str,
        variables: Optional[Dict[str, Any]] = None,
        requires_auth: bool = False,
        auto_refresh: bool = True,
    ) -> Dict[str, Any]:
        """
        Executes a GraphQL query/mutation against the Haraj endpoint.
        Handles token verification and automatic refresh.
        """
        if requires_auth:
            if not self.access_token:
                raise ValueError("Operation requires authentication. Please login first.")

            # Check if token is expired or expires in < 60 seconds
            current_time = int(time.time())
            if auto_refresh and self.at_valid_until and (self.at_valid_until - current_time < 60):
                logger.info("Access token expired or expiring soon, refreshing...")
                self.refresh_access_token()

        url_params = {
            "queryName": query_name,
            "clientId": self.client_id,
            "version": self.version,
        }

        headers = dict(self.default_headers)
        if self.access_token:
            headers["authorization"] = f"Bearer {self.access_token}"

        payload = {
            "query": query,
            "variables": variables or {},
        }

        response = self.session.post(
            self.BASE_GRAPHQL_URL,
            params=url_params,
            json=payload,
            headers=headers,
            timeout=self.timeout,
        )

        response.raise_for_status()
        data = response.json()

        # Handle GraphQL error or expired token response
        if "errors" in data and auto_refresh and self.refresh_token:
            for err in data["errors"]:
                msg = str(err.get("message", "")).lower()
                if "unauthorized" in msg or "jwt" in msg or "token" in msg:
                    logger.warning("Token unauthorized in response, attempting token refresh...")
                    if self.refresh_access_token():
                        # Retry once with refreshed token
                        if self.access_token:
                            headers["authorization"] = f"Bearer {self.access_token}"
                        retry_resp = self.session.post(
                            self.BASE_GRAPHQL_URL,
                            params=url_params,
                            json=payload,
                            headers=headers,
                            timeout=self.timeout,
                        )
                        retry_resp.raise_for_status()
                        return retry_resp.json()

        return data

    # --------------------------------------------------------------------------
    # Authentication Methods
    # --------------------------------------------------------------------------

    def check_phone_registered(self, phone: str) -> Dict[str, Any]:
        """
        Check if a phone number is registered on Haraj.
        """
        res = self._execute_graphql(
            query_name="isSignUpInputRegistered",
            query=QUERY_IS_SIGNUP_INPUT_REGISTERED,
            variables={"input": phone},
        )
        return (res.get("data") or {}).get("isSignUpInputRegistered") or {}

    def login(self, phone_or_username: str, password: str, old_token: str = "") -> Dict[str, Any]:
        """
        Log in using phone/username and password.
        Updates internal tokens and user state upon success.
        """
        self.phone = phone_or_username
        res = self._execute_graphql(
            query_name="login",
            query=MUTATION_LOGIN,
            variables={
                "username": phone_or_username,
                "password": password,
                "oldToken": old_token,
            },
        )

        login_data = (res.get("data") or {}).get("login") or {}
        status = login_data.get("status")

        if status == 200:
            self.access_token = login_data.get("accessToken")
            self.refresh_token = login_data.get("refreshToken")
            self.at_valid_until = login_data.get("ATvalidUntil", 0)
            self.rt_valid_until = login_data.get("RTvalidUntil", 0)
            self.username = login_data.get("username")
            self.user_level = login_data.get("ul")
            logger.info(f"Login successful for user: {self.username}")
        else:
            msg = login_data.get("message") or "Login failed"
            logger.error(f"Login failed: {msg} (Status: {status})")

        return login_data

    def get_tokens(self) -> Dict[str, Any]:
        """
        الحصول على التوكنات وبيانات الجلسة الحالية.
        Returns current authentication tokens and session metadata.
        """
        return {
            "access_token": self.access_token,
            "refresh_token": self.refresh_token,
            "at_valid_until": self.at_valid_until,
            "rt_valid_until": self.rt_valid_until,
            "username": self.username,
            "user_level": self.user_level,
        }

    def login_with_token(
        self,
        token: Optional[str] = None,
        refresh_token: Optional[str] = None,
        access_token: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        تسجيل الدخول المباشر باستخدام التوكن بدون الحاجة للرقم أو كلمة المرور.
        يمكن تمرير:
        - refresh_token: للتحقق من التوكن وتجديده تلقائياً وجلب اسم المستخدم.
        - access_token: لتعيين توكن الوصول مباشرة.
        - أو تمرير التوكن كأول وسيط token.

        Returns:
            dict: بيانات الدخول والتوكنات المحدثة وحالة العملية.
        """
        r_token = refresh_token or token
        a_token = access_token

        if r_token:
            self.refresh_token = r_token
            if a_token:
                self.access_token = a_token

            # محاولة التحقق وتجديد التوكن وجلب بيانات المستخدم
            success = self.refresh_access_token()
            if success:
                logger.info(f"Logged in successfully via token. User: {self.username}")
                return {
                    "status": 200,
                    "success": True,
                    "username": self.username,
                    "accessToken": self.access_token,
                    "refreshToken": self.refresh_token,
                    "ATvalidUntil": self.at_valid_until,
                    "RTvalidUntil": self.rt_valid_until,
                }

        # إذا تم تمرير access_token فقط أو لم ينجح refresh
        if a_token or (token and not self.access_token):
            self.access_token = a_token or token
            # تحقق سريع عبر استعلام خفيف مثل notes
            try:
                notes_res = self.get_notes(set_read=False)
                if notes_res.get("status") is not None:
                    return {
                        "status": 200,
                        "success": True,
                        "username": self.username,
                        "accessToken": self.access_token,
                        "refreshToken": self.refresh_token,
                    }
            except Exception:
                pass

        logger.error("Token login failed: Invalid or expired token.")
        return {
            "status": 401,
            "success": False,
            "message": "Invalid or expired token",
        }

    def refresh_access_token(self) -> bool:
        """
        Refresh the access token using the current refresh token.
        """
        if not self.refresh_token:
            logger.error("No refresh token available to refresh.")
            return False

        try:
            res = self._execute_graphql(
                query_name="refreshAccessToken",
                query=MUTATION_REFRESH_TOKEN,
                variables={"refreshToken": self.refresh_token},
                requires_auth=False,
                auto_refresh=False,
            )
            refresh_data = (res.get("data") or {}).get("refreshAccessToken") or {}
            if refresh_data.get("status") == 200 and refresh_data.get("accessToken"):
                self.access_token = refresh_data["accessToken"]
                if refresh_data.get("refreshToken"):
                    self.refresh_token = refresh_data["refreshToken"]
                self.at_valid_until = refresh_data.get("ATvalidUntil", self.at_valid_until)
                if refresh_data.get("username"):
                    self.username = refresh_data["username"]
                logger.info("Successfully refreshed access token.")
                return True
            else:
                logger.error(f"Token refresh failed: {refresh_data.get('message')}")
                return False
        except Exception as e:
            logger.error(f"Exception during token refresh: {e}")
            return False

    def logout(self):
        """
        Clear authentication tokens and session state.
        """
        self.access_token = None
        self.refresh_token = None
        self.at_valid_until = 0
        self.rt_valid_until = 0
        self.username = None
        self.user_level = None

    # --------------------------------------------------------------------------
    # Search & Discovery
    # --------------------------------------------------------------------------

    def search_suggest(self, initial_chars: str, tag: Optional[str] = None) -> List[str]:
        """
        Get search suggestions for a given keyword prefix.
        """
        res = self._execute_graphql(
            query_name="searchSuggest",
            query=QUERY_SEARCH_SUGGEST,
            variables={"initalChars": initial_chars, "tag": tag},
        )
        return ((res.get("data") or {}).get("searchSuggest") or {}).get("keywords") or []

    def search(
        self,
        query: str,
        page: int = 0,
        cities: Optional[List[str]] = None,
        city: Optional[str] = None,
        tag: Optional[str] = None,
        tags: Optional[List[str]] = None,
        limit: Optional[int] = None,
        only_with_image: Optional[bool] = None,
        only_with_video: Optional[bool] = None,
        after_post_date: Optional[int] = None,
        after_update_date: Optional[int] = None,
        order_by_post_id: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """
        Search for posts on Haraj.
        """
        variables: Dict[str, Any] = {
            "search": query,
            "page": page,
        }
        if cities is not None:
            variables["cities"] = cities
        if city is not None:
            variables["city"] = city
        if tag is not None:
            variables["tag"] = tag
        if tags is not None:
            variables["tags"] = tags
        if limit is not None:
            variables["limit"] = limit
        if only_with_image is not None:
            variables["onlyWithImage"] = only_with_image
        if only_with_video is not None:
            variables["onlyWithVideo"] = only_with_video
        if after_post_date is not None:
            variables["afterPostDate"] = after_post_date
        if after_update_date is not None:
            variables["afterUpdateDate"] = after_update_date
        if order_by_post_id is not None:
            variables["orderByPostId"] = order_by_post_id

        res = self._execute_graphql(
            query_name="search",
            query=QUERY_SEARCH,
            variables=variables,
        )
        return (res.get("data") or {}).get("search") or {}

    def get_similar_posts(self, post_id: int, lat: Optional[float] = None, lon: Optional[float] = None) -> Dict[str, Any]:
        """
        Fetch similar posts for a given post ID.
        """
        res = self._execute_graphql(
            query_name="similarPosts",
            query=QUERY_SIMILAR_POSTS,
            variables={"id": post_id, "lat": lat, "lon": lon},
        )
        return (res.get("data") or {}).get("similarPosts") or {}

    # --------------------------------------------------------------------------
    # Comments & Interaction
    # --------------------------------------------------------------------------

    def get_comments(
        self,
        post_id: int,
        page: Optional[int] = None,
        comments_id: Optional[List[int]] = None,
        newest_first: bool = False,
        oldest_first: bool = True,
    ) -> Dict[str, Any]:
        """
        Fetch comments for a given post ID.
        """
        variables: Dict[str, Any] = {
            "postId": post_id,
            "newestFirst": newest_first,
            "oldestFirst": oldest_first,
        }
        if self.access_token:
            variables["token"] = self.access_token
        if page is not None:
            variables["page"] = page
        if comments_id is not None:
            variables["commentsId"] = comments_id

        res = self._execute_graphql(
            query_name="comments",
            query=QUERY_COMMENTS,
            variables=variables,
        )
        return (res.get("data") or {}).get("comments") or {}

    def submit_comment(
        self,
        post_id: int,
        comment: str,
        reply_to_comment_id: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Submit a comment on a Haraj post.
        Requires an authenticated session.
        """
        if not self.access_token:
            raise ValueError("Submitting a comment requires an active authenticated session.")

        variables: Dict[str, Any] = {
            "token": self.access_token,
            "postId": int(post_id),
            "comment": comment,
            "replyToCommentId": reply_to_comment_id,
        }

        res = self._execute_graphql(
            query_name="submitComment",
            query=MUTATION_SUBMIT_COMMENT,
            variables=variables,
            requires_auth=True,
        )
        return (res.get("data") or {}).get("submitComment") or {}

    # --------------------------------------------------------------------------
    # Notifications / Notes
    # --------------------------------------------------------------------------

    def get_notes(self, set_read: bool = False) -> Dict[str, Any]:
        """
        Get user notifications/notes.
        Requires authentication.
        """
        if not self.access_token:
            raise ValueError("Getting notes requires an active authenticated session.")

        variables: Dict[str, Any] = {
            "token": self.access_token,
            "setRead": set_read,
        }

        res = self._execute_graphql(
            query_name="notes",
            query=QUERY_NOTES,
            variables=variables,
            requires_auth=True,
        )
        return (res.get("data") or {}).get("notes") or {}
