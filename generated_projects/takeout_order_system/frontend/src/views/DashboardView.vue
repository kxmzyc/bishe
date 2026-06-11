<template>
  <section class="dashboard">
    <div class="hero-panel">
      <div>
        <p>Generated Admin</p>
        <h2>基于Vue3和Spring Boot的外卖点餐系统</h2>
      </div>
      <el-tag size="large" type="success" effect="dark">Spring Boot API /api</el-tag>
    </div>
    <el-row :gutter="16" class="metric-row">
      <el-col :xs="24" :sm="8">
        <el-statistic title="数据模块" :value="11" />
      </el-col>
      <el-col :xs="24" :sm="8">
        <el-statistic title="字段总数" :value="167" />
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
        <strong>店铺</strong>
        <span>shop</span>
        <RouterLink to="/shop">进入管理</RouterLink>
      </article>
      <article>
        <strong>菜品分类</strong>
        <span>dish_category</span>
        <RouterLink to="/dish-category">进入管理</RouterLink>
      </article>
      <article>
        <strong>菜品</strong>
        <span>dish</span>
        <RouterLink to="/dish">进入管理</RouterLink>
      </article>
      <article>
        <strong>购物车</strong>
        <span>shopping_cart</span>
        <RouterLink to="/shopping-cart">进入管理</RouterLink>
      </article>
      <article>
        <strong>订单主</strong>
        <span>order_info</span>
        <RouterLink to="/order-info">进入管理</RouterLink>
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
        <strong>配送记录</strong>
        <span>delivery_record</span>
        <RouterLink to="/delivery-record">进入管理</RouterLink>
      </article>
      <article>
        <strong>菜品与店铺评价</strong>
        <span>dish_review</span>
        <RouterLink to="/dish-review">进入管理</RouterLink>
      </article>
    </section>
  </section>
</template>
