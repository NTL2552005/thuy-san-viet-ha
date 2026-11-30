const productDetails = {
  'aqua-bio': {
    name: 'Aqua Bio',
    category: 'Vi sinh',
    description: 'Thông tin mô tả sản phẩm đang cập nhật.',
    image: 'images/aqua-bio.svg'
  },
  'vi-sinh-day': {
    name: 'Vi sinh đáy',
    category: 'Vi sinh',
    description: 'Thông tin sản phẩm đang cập nhật.',
    image: 'images/san-pham-placeholder.svg'
  },
  'vi-sinh-duong-ruot': {
    name: 'Vi sinh đường ruột',
    category: 'Vi sinh',
    description: 'Thông tin sản phẩm đang cập nhật.',
    image: 'images/san-pham-placeholder.svg'
  },
  'khoang-tong-hop': {
    name: 'Khoáng tổng hợp',
    category: 'Khoáng chất',
    description: 'Thông tin sản phẩm đang cập nhật.',
    image: 'images/san-pham-placeholder.svg'
  },
  'vitamin-c': {
    name: 'Vitamin C',
    category: 'Dinh dưỡng',
    description: 'Thông tin sản phẩm đang cập nhật.',
    image: 'images/san-pham-placeholder.svg'
  },
  yucca: {
    name: 'Yucca',
    category: 'Xử lý nước',
    description: 'Thông tin sản phẩm đang cập nhật.',
    image: 'images/san-pham-placeholder.svg'
  },
  'dinh-duong-bo-sung': {
    name: 'Dinh dưỡng bổ sung',
    category: 'Dinh dưỡng',
    description: 'Thông tin sản phẩm đang cập nhật.',
    image: 'images/san-pham-placeholder.svg'
  },
  'men-xu-ly-nuoc': {
    name: 'Men xử lý nước',
    category: 'Chất lượng nước',
    description: 'Thông tin sản phẩm đang cập nhật.',
    image: 'images/san-pham-placeholder.svg'
  }
};

const requestedProduct = new URLSearchParams(window.location.search).get('product');

if (requestedProduct) {
  const product = productDetails[requestedProduct];

  if (product) {
    document.title = `${product.name} | Thủy sản Việt Hà`;
    document.getElementById('product-name').textContent = product.name;
    document.getElementById('product-category').textContent = product.category;
    document.getElementById('product-description').textContent = product.description;

    const image = document.getElementById('product-detail-image');
    image.src = product.image;
    image.alt = `Hình ảnh minh họa sản phẩm ${product.name}`;
  } else {
    document.title = 'Không tìm thấy sản phẩm | Thủy sản Việt Hà';
    document.getElementById('product-name').textContent = 'Sản phẩm không tồn tại';
    document.getElementById('product-category').textContent = 'Sản phẩm';
    document.getElementById('product-description').textContent = 'Không tìm thấy sản phẩm này.';
    document.getElementById('product-detail-image').src = 'images/san-pham-placeholder.svg';
  }
}
