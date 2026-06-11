<template>
  <main class="app-shell">
    <aside class="sidebar">
      <div class="brand">
        <strong>基于Vue3和Spring Boot的外卖点餐系统</strong>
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
        <RouterLink to="/shop">
          <span>店铺</span>
          <small>shop</small>
        </RouterLink>
        <RouterLink to="/dish-category">
          <span>菜品分类</span>
          <small>dish_category</small>
        </RouterLink>
        <RouterLink to="/dish">
          <span>菜品</span>
          <small>dish</small>
        </RouterLink>
        <RouterLink to="/shopping-cart">
          <span>购物车</span>
          <small>shopping_cart</small>
        </RouterLink>
        <RouterLink to="/order-info">
          <span>订单主</span>
          <small>order_info</small>
        </RouterLink>
        <RouterLink to="/order-item">
          <span>订单明细</span>
          <small>order_item</small>
        </RouterLink>
        <RouterLink to="/payment-record">
          <span>支付记录</span>
          <small>payment_record</small>
        </RouterLink>
        <RouterLink to="/delivery-record">
          <span>配送记录</span>
          <small>delivery_record</small>
        </RouterLink>
        <RouterLink to="/dish-review">
          <span>菜品与店铺评价</span>
          <small>dish_review</small>
        </RouterLink>
      </nav>
    </aside>
    <section class="workspace">
      <header class="topbar">
        <div>
          <p>Bishe Factory</p>
          <h1>基于Vue3和Spring Boot的外卖点餐系统</h1>
        </div>
        <el-tag type="success" effect="plain">CRUD Ready</el-tag>
      </header>
      <RouterView />
    </section>
  </main>
</template>
