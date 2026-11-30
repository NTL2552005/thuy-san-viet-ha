const articleDetails = {
  'chi-so-nuoc-ao': {
    title: 'Theo dõi các chỉ số nước ao nuôi',
    category: 'Chất lượng nước',
    intro: 'Ghi nhận đều đặn các lần kiểm tra giúp dễ so sánh chất lượng nước ao nuôi theo thời gian.',
    cover: '/static/images/bai-viet-placeholder.svg'
  },
  'mau-nuoc-do-trong': {
    title: 'Ghi nhận màu nước và độ trong',
    category: 'Chất lượng nước',
    intro: 'Quan sát và ghi chú màu nước, độ trong giúp theo dõi những thay đổi của ao nuôi.',
    cover: '/static/images/bai-viet-placeholder.svg'
  },
  'nhiet-do-ao-nuoi': {
    title: 'Theo dõi nhiệt độ ao nuôi',
    category: 'Môi trường ao',
    intro: 'Ghi lại thời điểm và kết quả đo để nhận biết biến động nhiệt độ trong ngày.',
    cover: '/static/images/bai-viet-placeholder.svg'
  },
  'lich-cho-an': {
    title: 'Ghi chép lịch cho ăn',
    category: 'Quản lý ao nuôi',
    intro: 'Ghi lại thời gian, lượng thức ăn và quan sát trong quá trình chăm sóc ao nuôi.',
    cover: '/static/images/bai-viet-placeholder.svg'
  },
  'chuan-bi-ao': {
    title: 'Chuẩn bị ao trước khi thả giống',
    category: 'Chuẩn bị ao',
    intro: 'Rà soát và ghi nhận các hạng mục chuẩn bị trước khi bắt đầu vụ nuôi.',
    cover: '/static/images/bai-viet-placeholder.svg'
  },
  'oxy-hoa-tan': {
    title: 'Theo dõi oxy hòa tan',
    category: 'Chất lượng nước',
    intro: 'Ghi lại kết quả đo oxy hòa tan cùng thời điểm và vị trí để tiện theo dõi xu hướng.',
    cover: '/static/images/bai-viet-placeholder.svg'
  },
  'ke-hoach-kiem-tra-ao': {
    title: 'Lập kế hoạch kiểm tra ao định kỳ',
    category: 'Quản lý ao nuôi',
    intro: 'Sắp xếp lịch quan sát, đo kiểm và ghi chép phù hợp với quy trình của ao.',
    cover: '/static/images/bai-viet-placeholder.svg'
  }
};

const requestedArticle = new URLSearchParams(window.location.search).get('article');

if (requestedArticle) {
  const article = articleDetails[requestedArticle];

  if (article) {
    document.title = `${article.title} | Thủy sản Việt Hà`;
    document.getElementById('article-title').textContent = article.title;
    document.getElementById('article-category').textContent = article.category;
    document.getElementById('article-intro').textContent = article.intro;
    document.getElementById('article-cover').src = article.cover;
    document.getElementById('article-cover').alt = `Minh họa bài viết ${article.title}`;
    document.getElementById('article-section-one-title').textContent = 'Nội dung bài viết';
    document.getElementById('article-section-one-copy').textContent = 'Đang cập nhật';
    document.getElementById('article-details-list').hidden = true;
    document.getElementById('article-section-two-title').textContent = 'Thông tin bổ sung';
    document.getElementById('article-section-two-copy').textContent = 'Đang cập nhật';
  } else {
    document.title = 'Không tìm thấy bài viết | Thủy sản Việt Hà';
    document.getElementById('article-title').textContent = 'Bài viết không tồn tại';
    document.getElementById('article-category').textContent = 'Kỹ thuật';
    document.getElementById('article-intro').textContent = 'Không tìm thấy bài viết này.';
    document.getElementById('article-cover').src = '/static/images/bai-viet-placeholder.svg';
    document.getElementById('article-section-one-title').textContent = 'Nội dung bài viết';
    document.getElementById('article-section-one-copy').textContent = 'Không tìm thấy bài viết này.';
    document.getElementById('article-details-list').hidden = true;
    document.getElementById('article-section-two-title').hidden = true;
    document.getElementById('article-section-two-copy').hidden = true;
  }
}
