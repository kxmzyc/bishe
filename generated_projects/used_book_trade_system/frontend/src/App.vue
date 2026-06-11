<template>
  <main class="app-shell">
    <aside class="sidebar">
      <div class="brand">
        <strong>基于Vue3和Spring Boot的二手书交易系统</strong>
        <span>Vue3 Admin Scaffold</span>
      </div>
      <nav>
        <RouterLink to="/">
          <span>工作台</span>
          <small>dashboard</small>
        </RouterLink>
        <RouterLink to="/sys-user">
          <span>系统用户</span>
          <small>sys_user</small>
        </RouterLink>
        <RouterLink to="/user-address">
          <span>用户收货地址</span>
          <small>user_address</small>
        </RouterLink>
        <RouterLink to="/book-category">
          <span>图书分类</span>
          <small>book_category</small>
        </RouterLink>
        <RouterLink to="/book">
          <span>二手书商品</span>
          <small>book</small>
        </RouterLink>
        <RouterLink to="/book-image">
          <span>图书图片</span>
          <small>book_image</small>
        </RouterLink>
        <RouterLink to="/favorite">
          <span>图书收藏</span>
          <small>favorite</small>
        </RouterLink>
        <RouterLink to="/cart-item">
          <span>购物车明细</span>
          <small>cart_item</small>
        </RouterLink>
        <RouterLink to="/trade-order">
          <span>交易订单</span>
          <small>trade_order</small>
        </RouterLink>
        <RouterLink to="/order-item">
          <span>订单明细</span>
          <small>order_item</small>
        </RouterLink>
        <RouterLink to="/payment-record">
          <span>支付记录</span>
          <small>payment_record</small>
        </RouterLink>
        <RouterLink to="/review">
          <span>交易评价</span>
          <small>review</small>
        </RouterLink>
      </nav>
    </aside>
    <section class="workspace">
      <header class="topbar">
        <div>
          <p>Bishe Factory</p>
          <h1>基于Vue3和Spring Boot的二手书交易系统</h1>
        </div>
        <el-tag type="success" effect="plain">CRUD Ready</el-tag>
      </header>
      <RouterView />
    </section>
  </main>
</template>
