<template>
  <section class="dashboard">
    <div class="hero-panel">
      <div>
        <p>Generated Admin</p>
        <h2>基于Vue3和Spring Boot的二手书交易系统</h2>
      </div>
      <el-tag size="large" type="success" effect="dark">Spring Boot API /api</el-tag>
    </div>
    <el-row :gutter="16" class="metric-row">
      <el-col :xs="24" :sm="8">
        <el-statistic title="数据模块" :value="11" />
      </el-col>
      <el-col :xs="24" :sm="8">
        <el-statistic title="字段总数" :value="133" />
      </el-col>
      <el-col :xs="24" :sm="8">
        <el-statistic title="CRUD 页面" :value="11" />
      </el-col>
    </el-row>
    <section class="module-grid">
      <article>
        <strong>系统用户</strong>
        <span>sys_user</span>
        <RouterLink to="/sys-user">进入管理</RouterLink>
      </article>
      <article>
        <strong>用户收货地址</strong>
        <span>user_address</span>
        <RouterLink to="/user-address">进入管理</RouterLink>
      </article>
      <article>
        <strong>图书分类</strong>
        <span>book_category</span>
        <RouterLink to="/book-category">进入管理</RouterLink>
      </article>
      <article>
        <strong>二手书商品</strong>
        <span>book</span>
        <RouterLink to="/book">进入管理</RouterLink>
      </article>
      <article>
        <strong>图书图片</strong>
        <span>book_image</span>
        <RouterLink to="/book-image">进入管理</RouterLink>
      </article>
      <article>
        <strong>图书收藏</strong>
        <span>favorite</span>
        <RouterLink to="/favorite">进入管理</RouterLink>
      </article>
      <article>
        <strong>购物车明细</strong>
        <span>cart_item</span>
        <RouterLink to="/cart-item">进入管理</RouterLink>
      </article>
      <article>
        <strong>交易订单</strong>
        <span>trade_order</span>
        <RouterLink to="/trade-order">进入管理</RouterLink>
      </article>
      <article>
        <strong>订单明细</strong>
        <span>order_item</span>
        <RouterLink to="/order-item">进入管理</RouterLink>
      </article>
      <article>
        <strong>支付记录</strong>
        <span>payment_record</span>
        <RouterLink to="/payment-record">进入管理</RouterLink>
      </article>
      <article>
        <strong>交易评价</strong>
        <span>review</span>
        <RouterLink to="/review">进入管理</RouterLink>
      </article>
    </section>
  </section>
</template>
